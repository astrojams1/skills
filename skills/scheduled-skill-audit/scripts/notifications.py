"""Review leads for phone previews. Never retain the message, infer delivery or send a push."""
import re


def first_sentence(message):
    text = re.sub(r'</?routine_summary\s*>', '', message, flags=re.I).strip()
    text = re.sub(r'[*_`]+', '', text)
    # A short headline on its own line may be the only thing the owner sees.
    return re.split(r'\r?\n|(?<=[.!?])\s+', text, maxsplit=1)[0].strip()


def preview_issue(message):
    lead = first_sentence(message).lower().replace("’", "'")
    if not lead:
        return 'empty preview'
    inbound = re.search(r"\b(?:asked|asks|wants? to know|wondered|inquiring|inquired|requested|"
                        r"reached out|wrote (?:in|back)|has a question|new (?:question|inquiry|request))\b", lead)
    result = re.search(r"\b(?:sent|told|confirmed|declined|quoted|approved|refunded|booked|resolved|"
                       r"unsent|unanswered|no (?:reply|response)|not yet|couldn't|can't|failed|"
                       r"awaiting|waiting|pending|blocked|still owe|didn't|haven't|held|on hold|"
                       r"answered (?:yes|no|that|with)|replied (?:yes|no|that|with))\b", lead)
    if inbound and not result:
        return 'request without outcome'
    if re.fullmatch(r"(?:i |we |the )?(?:answered|replied|responded|reply sent|sent a reply|"
                    r"answered (?:the |their )?(?:question|email|customer)|handled|done)[.!]?", lead):
        return 'reply without answer'
    return None


def inspect_pushes(calls):
    """One entry per distinct tool call, including earlier turns even after a successful retry."""
    issues = [preview_issue(message) for message in calls.values()]
    return dict(count=len(calls), flagged=sum(bool(issue) for issue in issues),
                reasons=sorted(set(filter(None, issues))))
