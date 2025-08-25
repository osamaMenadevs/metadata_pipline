import json
from bs4 import BeautifulSoup

def extract_plain_text_body(email_data):
    """
    Extracts the plain text content from the HTML body of an email.

    Args:
        email_data (dict): A dictionary containing the email data,
                           expected to have a 'body' key with a 'content' key.

    Returns:
        str: The plain text content of the email body, or a message if the body is not found.
    """
    import os
    os.system("pip install beautifulsoup4")
    if email_data:
        email_body = email_data.get("body")
        if email_body and email_body.get("content"):
            soup = BeautifulSoup(email_body.get("content"), 'html.parser')
            plain_text_body = soup.get_text(separator='\n')
            return plain_text_body
        else:
            return "Email body not found."
    else:
        return "No email data available."