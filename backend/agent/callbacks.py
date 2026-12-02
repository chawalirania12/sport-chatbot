from langchain.callbacks.base import BaseCallbackHandler
from typing import Any, Dict, List
import queue


class StreamlitCallbackHandler(BaseCallbackHandler):
    """
    Capture les étapes de raisonnement de l'agent
    et les envoie vers Streamlit via une queue
    """

    def __init__(self, thought_queue: queue.Queue):
        self.thought_queue = thought_queue

    def on_agent_action(self, action, **kwargs):
        """Quand l'agent utilise un outil"""
        self.thought_queue.put({
            "type": "action",
            "tool": action.tool,
            "input": str(action.tool_input)
        })

    def on_tool_end(self, output: str, **kwargs):
        """Quand un outil retourne un résultat"""
        self.thought_queue.put({
            "type": "observation",
            "output": str(output)[:300]  # Limiter la taille
        })

    def on_agent_finish(self, finish, **kwargs):
        """Quand l'agent termine"""
        self.thought_queue.put({
            "type": "finish",
            "output": finish.return_values.get("output", "")
        })

    def on_llm_start(self, serialized, prompts, **kwargs):
        """Quand le LLM commence à réfléchir"""
        self.thought_queue.put({
            "type": "thinking",
            "message": "🧠 Analyse en cours..."
        })

    def on_chain_start(self, serialized, inputs, **kwargs):
        """Quand la chaîne démarre"""
        self.thought_queue.put({
            "type": "start",
            "message": "🚀 Démarrage de l'analyse..."
        })