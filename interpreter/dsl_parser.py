class DSLBlock:
    def __init__(self, intent, reply=None, action=None):
        self.intent = intent
        self.reply = reply
        self.action = action

def parse_dsl(path):
    blocks = []
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    sections = content.split("---")
    for sec in sections:
        lines = [l.strip() for l in sec.split("\n") if l.strip()]
        if not lines:
            continue

        intent, reply, action = None, None, None
        for line in lines:
            if line.startswith("intent:"):
                intent = line.replace("intent:", "").strip()
            elif line.startswith("reply:"):
                reply = line.replace("reply:", "").strip()
            elif line.startswith("action:"):
                action = line.replace("action:", "").strip()

        blocks.append(DSLBlock(intent, reply, action))
    return blocks
