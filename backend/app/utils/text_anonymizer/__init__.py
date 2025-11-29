"""Text Anonymizer: A library for anonymizing and de-anonymizing text."""

__version__ = "0.1.0"

from backend.app.utils.text_anonymizer.anonymizer_core import anonymize, deanonymize
from backend.app.utils.text_anonymizer.anonymizer_main import main

__all__ = ["anonymize", "deanonymize", "main", "__version__"]
