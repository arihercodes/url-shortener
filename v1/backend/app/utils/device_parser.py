from user_agents import parse

def parse_device(user_agent: str) -> str:
    if not user_agent:
        return "Unknown"
    ua = parse(user_agent)
    if ua.is_mobile:
        return "Mobile"
    elif ua.is_tablet:
        return "Tablet"
    elif ua.is_pc:
        return "Desktop"
    else:
        return "Other"