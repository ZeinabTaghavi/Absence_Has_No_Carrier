"""Compute a minimal top-replacement between logs/last_pushed.md and REPORT.md.
Prints JSON: {"start":1,"end":<old prefix end index>,"text":<new prefix>} ; tab index = 1 + utf16 offset."""
import json
def u16(s): return len(s.encode('utf-16-le'))//2
old=open('logs/last_pushed.md').read().rstrip('\n'); new=open('REPORT.md').read().rstrip('\n')
i=0
while i<min(len(old),len(new)) and old[-1-i]==new[-1-i]: i+=1
op, np_ = old[:len(old)-i], new[:len(new)-i]
print(json.dumps(dict(start=1, end=1+u16(op), text=np_, new_end=2+u16(new))))
