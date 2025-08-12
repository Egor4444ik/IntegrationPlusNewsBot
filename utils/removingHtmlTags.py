def remove_html_tags(content: str) -> str:
    in_tag = False
    result = []
    
    for char in content:
        if char == '<':
            in_tag = True
        elif char == '>':
            in_tag = False
        elif not in_tag:
            result.append(char)
    
    return ''.join(result)