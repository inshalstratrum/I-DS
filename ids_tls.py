"""Keep the shipped CA bundle readable outside volatile one-file extraction."""
import hashlib
import os
import ssl
import tempfile
from pathlib import Path


def configure_frozen_ca(source, directory):
    source = Path(source)
    directory = Path(directory)
    data = source.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"cacert-{digest}.pem"
    if not target.is_file() or target.read_bytes() != data:
        with tempfile.NamedTemporaryFile(dir=directory, delete=False) as output:
            temporary = Path(output.name)
            output.write(data)
        try:
            os.replace(temporary, target)
        finally:
            temporary.unlink(missing_ok=True)
    target = target.resolve(strict=True)
    ssl.create_default_context(cafile=str(target))
    # Process-local defaults only; never disable TLS verification.
    for variable in ("SSL_CERT_FILE", "CURL_CA_BUNDLE", "REQUESTS_CA_BUNDLE"):
        value = os.environ.get(variable)
        if not value or not Path(value).is_file() or any(
            part.upper().startswith("_MEI") for part in Path(value).parts
        ):
            os.environ[variable] = str(target)
    return target
