class IssueClassifier:
    EMERGENCY_KEYWORDS = ["burst", "flood", "leaking badly", "exploded", "severe leak"]

    def is_emergency(self, issue_text):
        issue_lower = issue_text.lower()
        return any(k in issue_lower for k in self.EMERGENCY_KEYWORDS)
