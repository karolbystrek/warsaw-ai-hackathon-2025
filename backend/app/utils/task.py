from backend.app.models import EmailMessage


def process_email(email: EmailMessage):
    mail: dict = email.to_dict()
    # TODO parse to Email model,
    # anonymize(email)
    return True
