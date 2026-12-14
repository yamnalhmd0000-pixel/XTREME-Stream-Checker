# Usage / الاستخدام

Requires Python 3.9+; no third-party dependencies.

Run `python stream_checker.py --workers 4 https://example.com/stream.m3u8`.
Run tests with `python -m unittest -v`.
Only inspect streams you own or are authorized to test. Results omit URLs to avoid printing credentials.

This initial version samples response bytes and measures response-header latency. It does not validate HLS segments, continuous playback, subscription expiration, or total stream health. Socket timeout is not a hard overall deadline.

## العربية
أداة أولية لفحص الروابط المصرح بها وقياس زمن الاستجابة والتعرف على نوع البث. لا تتحقق بعد من صلاحية الاشتراك أو استمرارية التشغيل.
