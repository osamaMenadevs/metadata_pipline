def format_datetime(dt):
    """Format datetime nicely with timezone"""
    if not dt:
        return None
    return dt.strftime("%Y-%m-%d %I:%M %p (%Z)")
