import anthropic
from rag.retriever import retrieve

class GridAdvisorAgent:
    """
    LLM-powered advisor that explains grid events
    by consulting ENTSO-E and German grid standards.
    Triggered when simulation agents take action.
    """

    def __init__(self):
        # Uses ANTHROPIC_API_KEY from environment variables
        self.client = anthropic.Anthropic()
        self.explanation_log = []
        self._explanation_cache = {}  # Cache explanations to avoid duplicate LLM calls
    
    def explain_event(self, grid_state, agent_action) -> str:
        """
        Called when GridOperator or RenewableAggregator acts.
        Returns a plain-English explanation grounded in real standards.
        """
        # Extract action string for caching
        if isinstance(agent_action, str):
            action_str = agent_action
        else:
            action_str = getattr(agent_action, 'action', str(agent_action))

        # Check cache for similar actions
        cache_key = action_str.split()[0] if action_str else "unknown"
        if cache_key in self._explanation_cache:
            explanation = self._explanation_cache[cache_key]
            self.explanation_log.append({
                "step": grid_state.step,
                "hour": grid_state.hour,
                "action": action_str,
                "explanation": explanation + " (cached)"
            })
            return explanation

        # Build targeted query from what just happened
        query = self._build_query(grid_state, agent_action)
        
        # Retrieve relevant chunks from ENTSO-E docs
        context_chunks = retrieve(query, n_results=3)
        context = "\n\n---\n\n".join(context_chunks) if context_chunks else "No relevant context found in standards."
        
        # Format the action depending on if it's a string or an object
        if isinstance(agent_action, str):
            action_str = agent_action
            mw_involved = "Unknown"
            reason = "Grid stabilization"
            # Try to extract action type for query building
            if "Hydro" in action_str: action_type = "DISPATCH_HYDRO"
            elif "Solar" in action_str or "Wind" in action_str: action_type = "CURTAIL_SOLAR" # simplified
            elif "LOAD SHED" in action_str: action_type = "LOAD_SHEDDING"
            elif "Thermal" in action_str: action_type = "DISPATCH_THERMAL"
            else: action_type = "OTHER"
        else:
            action_str = getattr(agent_action, 'action', str(agent_action))
            mw_involved = getattr(agent_action, 'mw_involved', "Unknown")
            reason = getattr(agent_action, 'reason', "Grid stabilization")
            action_type = action_str
            
        # Ask LLM to explain using retrieved context
        prompt = f"""You are an expert on German grid operations.
        
A grid event just occurred:
- Frequency: {grid_state.frequency_hz:.3f} Hz
- Mismatch: {grid_state.mismatch_mw:.1f} MW
- Agent action: {action_str}

Relevant excerpts from ENTSO-E operational standards:
{context}

In 2-3 sentences, explain:
1. Why this action was necessary (domain context)
2. Which standard or threshold triggered it (refer to the text if available, e.g. ENTSO-E Article 3.1)
3. What would happen if no action was taken

Use simple language. Include the German technical term where relevant."""

        try:
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=300,
                messages=[{"role": "user", "content": prompt}]
            )
            explanation = response.content[0].text
        except anthropic.AuthenticationError:
            explanation = f"(Simulated Explanation - API Key Missing)\nBased on standard operational responses, the {action_str} was triggered to stabilize the grid. Under ENTSO-E guidelines, this mechanism mitigates critical frequency thresholds to prevent cascading outages."
        except Exception as e:
            if "api_key" in str(e).lower() or "authentication method" in str(e).lower():
                explanation = f"(Simulated Explanation - API Key Missing)\nBased on standard operational responses, the {action_str} was triggered to stabilize the grid. Under ENTSO-E guidelines, this mechanism mitigates critical frequency thresholds to prevent cascading outages."
            else:
                explanation = f"LLM Explanation failed: {str(e)}"
            
        self.explanation_log.append({
            "step": grid_state.step,
            "hour": grid_state.hour,
            "action": action_str,
            "explanation": explanation
        })

        # Cache the explanation for similar actions
        if cache_key and cache_key not in self._explanation_cache:
            self._explanation_cache[cache_key] = explanation

        return explanation
    
    def _build_query(self, state, action) -> str:
        """Convert grid event into a search query for the vector DB."""
        if isinstance(action, str):
            action_str = action
        else:
            action_str = getattr(action, 'action', "")
            
        if "Hydro" in action_str:
            return "primary reserve activation frequency deviation hydro response"
        elif "Solar" in action_str or "Wind" in action_str:
            return "feed-in management renewable curtailment oversupply frequency rise"
        elif "LOAD SHED" in action_str:
            return "emergency load shedding frequency collapse Lastabwurf thresholds"
        elif "Thermal" in action_str:
            return "secondary reserve activation thermal ramp rate balancing energy"
        else:
            return f"grid balancing {action_str} frequency regulation Germany"
