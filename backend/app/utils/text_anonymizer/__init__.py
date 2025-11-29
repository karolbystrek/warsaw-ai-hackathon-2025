"""Text Anonymizer: A library for anonymizing and de-anonymizing text."""

__version__ = "0.1.0"

from backend.app.utils.text_anonymizer.core import anonymize, deanonymize

__all__ = ["anonymize", "deanonymize", "__version__"]
