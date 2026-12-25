from pathlib import Path
import ssl
import stratum_download_studio as studio
from ids_tls import configure_frozen_ca


def test_frozen_ca_survives_extraction_cleanup(tmp_path, monkeypatch):
    original = Path(__file__).resolve().parents[1] / ".deps" / "certifi" / "cacert.pem"
    source = tmp_path / "_MEI123" / "cacert.pem"
    source.parent.mkdir()
    source.write_bytes(original.read_bytes())
    for name in ("SSL_CERT_FILE", "CURL_CA_BUNDLE", "REQUESTS_CA_BUNDLE"):
        monkeypatch.setenv(name, str(source))
    target = configure_frozen_ca(source, tmp_path / "trust")
    source.unlink()
    assert target.read_bytes() == original.read_bytes()
    assert ssl.create_default_context(cafile=str(target)).cert_store_stats()["x509_ca"] > 0
    import os
    assert all(os.environ[name] == str(target) for name in
               ("SSL_CERT_FILE", "CURL_CA_BUNDLE", "REQUESTS_CA_BUNDLE"))


def test_split_streams_above_requested_height_can_be_selected():
    selector = studio.build_format_selector("MP4", 360)
    assert "bestvideo+bestaudio" in selector.split("/")
    with studio.yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        formats = [
            {"format_id": "v", "protocol": "https", "height": 720, "vcodec": "avc1", "acodec": "none", "ext": "mp4"},
            {"format_id": "a", "protocol": "https", "vcodec": "none", "acodec": "mp4a", "ext": "m4a"},
        ]
        selected = ydl._select_formats(formats, ydl.build_format_selector(selector))
    assert selected and selected[0]["format_id"] == "v+a"


def test_actionable_errors_are_safe():
    assert "compatible playable stream" in studio.customer_extraction_error("Requested format is not available")
    assert "TLS verification remains enabled" in studio.customer_extraction_error("curl: (77) error setting certificate verify locations")

def test_720p_split_is_preferred_to_360p_combined():
    formats = [
        {"format_id": "audio", "protocol": "https", "vcodec": "none", "acodec": "mp4a.40.2", "ext": "m4a"},
        {"format_id": "low", "protocol": "https", "height": 360, "vcodec": "avc1", "acodec": "mp4a.40.2", "ext": "mp4"},
        {"format_id": "high", "protocol": "https", "height": 720, "vcodec": "avc1", "acodec": "none", "ext": "mp4"},
    ]
    with studio.yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        selected = ydl._select_formats(formats, ydl.build_format_selector(studio.build_format_selector("MP4", 720)))
    assert selected[0]["format_id"] == "high+audio"
    assert selected[0]["height"] == 720


def test_plan_diagnostic_uses_worker_selector_without_downloading(monkeypatch):
    calls = []
    class FakeYDL:
        def __init__(self, options):
            assert options["skip_download"] is True
            assert options["format"] == studio.build_format_selector("MP4", 720)
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def extract_info(self, url, download):
            calls.append(download)
            return {"format_id": "video+audio", "height": 720, "formats": [{"vcodec": "avc1", "acodec": "none"}]}
    monkeypatch.setattr(studio.yt_dlp, "YoutubeDL", FakeYDL)
    result = studio.inspect_download_plan("https://example.com/media", "MP4", 720)
    assert calls == [False] and result["selected_height"] == 720


def test_format_retry_is_bounded_before_output(tmp_path, monkeypatch):
    attempts = []
    class FakeYDL:
        def __init__(self, options): pass
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def extract_info(self, url, download):
            attempts.append(download)
            raise RuntimeError("Requested format is not available")
    monkeypatch.setattr(studio.yt_dlp, "YoutubeDL", FakeYDL)
    results = []
    worker = studio.DownloadThread("12345678", "https://example.com/media", str(tmp_path / "file-12345678.%(ext)s"), "", "MP4", save_dir=tmp_path)
    worker.finished.connect(lambda *result: results.append(result))
    worker.run()
    assert attempts == [True, True]
    assert results and results[0][1] is False

def test_split_audio_with_unknown_codec_does_not_force_lower_combined_stream():
    formats = [
        {"format_id": "aud", "protocol": "m3u8_native", "vcodec": "none", "acodec": None, "ext": "mp4"},
        {"format_id": "low", "protocol": "m3u8_native", "height": 360, "vcodec": "avc1", "acodec": "mp4a.40.2", "ext": "mp4"},
        {"format_id": "high", "protocol": "m3u8_native", "height": 720, "vcodec": "avc1", "acodec": "none", "ext": "mp4"},
    ]
    with studio.yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        result = ydl._select_formats(formats, ydl.build_format_selector(studio.build_format_selector("MP4", 720)))
    assert result[0]["format_id"] == "high+aud"
    assert result[0]["height"] == 720


def test_http_refusal_after_progress_preserves_partial_and_primary_error(tmp_path, monkeypatch):
    attempts = []
    partial = tmp_path / "fixture-12345678.f1.mp4.part"
    payload = b"synthetic partial"
    class FakeYDL:
        def __init__(self, options): self.options = options
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def extract_info(self, url, download):
            attempts.append(self.options)
            partial.write_bytes(payload)
            self.options["progress_hooks"][0]({
                "status": "downloading", "downloaded_bytes": len(payload),
                "total_bytes": 1024, "tmpfilename": str(partial),
                "filename": str(partial.with_suffix("")),
            })
            raise RuntimeError("HTTP Error 403: Forbidden")
    monkeypatch.setattr(studio.yt_dlp, "YoutubeDL", FakeYDL)
    worker = studio.DownloadThread("12345678", "https://www.youtube.com/watch?v=synthetic",
                                   str(tmp_path / "fixture-12345678.%(ext)s"), "", "MP4", save_dir=tmp_path)
    finished = []
    worker.finished.connect(lambda *args: finished.append(args))
    worker.run()
    assert len(attempts) == 1
    assert finished[0][1] is False
    assert "HTTP 403" in finished[0][2] and "Transfer stopped" in finished[0][2]
    assert "compatible playable stream" not in finished[0][2]
    assert partial.read_bytes() == payload and str(partial) in worker.temporary_paths


def test_failed_bounded_retry_retains_initial_error(tmp_path, monkeypatch):
    attempts = []
    class FakeYDL:
        def __init__(self, options): pass
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def extract_info(self, url, download):
            attempts.append(url)
            if len(attempts) == 1:
                raise RuntimeError("HTTP Error 403: Forbidden")
            raise RuntimeError("Requested format is not available")
    monkeypatch.setattr(studio.yt_dlp, "YoutubeDL", FakeYDL)
    worker = studio.DownloadThread("12345678", "https://www.youtube.com/watch?v=synthetic",
                                   str(tmp_path / "fixture-12345678.%(ext)s"), "", "MP4", save_dir=tmp_path)
    finished = []
    worker.finished.connect(lambda *args: finished.append(args))
    worker.run()
    assert len(attempts) == 2
    assert finished[0][1] is False
    assert "HTTP 403" in finished[0][2] and "Alternate attempt also failed" in finished[0][2]
    assert "compatible playable stream" in finished[0][2]
