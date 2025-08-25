import os
from O365 import Account, FileSystemTokenBackend
from dotenv import load_dotenv

load_dotenv()  
def get_account():
    credentials = (
        os.getenv("O365_CLIENT_ID"),
        os.getenv("O365_CLIENT_SECRET")
    )

    tenant_id = os.getenv("O365_TENANT_ID")

    token_backend = FileSystemTokenBackend(token_path='.', token_filename='o365_token.txt')
    account = Account(
        credentials,
        tenant_id=tenant_id,
        token_backend=token_backend
    )

    if not account.is_authenticated:
        account.authenticate(scopes=[
            'offline_access',
            'openid',
            'profile',
            'https://graph.microsoft.com/User.Read',
            'https://graph.microsoft.com/Mail.Read',
            'https://graph.microsoft.com/Mail.ReadWrite',
            'https://graph.microsoft.com/Files.Read',
            'https://graph.microsoft.com/Files.ReadWrite',
            'https://graph.microsoft.com/Calendars.Read'
        ])
    return account
