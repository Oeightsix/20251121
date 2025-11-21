class DSLRuntime:
    def __init__(self, blocks):
        self.blocks = blocks

    def run_intent(self, intent):
        for block in self.blocks:
            if block.intent == intent:
                return {
                    "reply": block.reply,
                    "action": block.action
                }
        return {"reply": "抱歉，我没有理解你的意图。"}
