# Usage / الاستخدام

Requires Python 3.9+; no third-party dependencies.

Run `python stream_checker.py --workers 4 https://example.com/stream.m3u8`.
Run tests with `python -m unittest -v`.
Only inspect streams you own or are authorized to test. Results omit URLs to avoid printing credentials.

This initial version samples response bytes and measures response-header latency. It does not validate HLS segments, continuous playback, subscription expiration, or total stream health. Socket timeout is not a hard overall deadline.

## العربية
أداة أولية لفحص الروابط المصرح بها وقياس زمن الاستجابة والتعرف على نوع البث. لا تتحقق بعد من صلاحية الاشتراك أو استمرارية التشغيل.

## Sampling / أخذ العينات

`--timeout 8` sets the socket timeout in seconds (valid range: greater than zero through 120). Fragmented signatures may be accumulated up to 8192 bytes. A plain M3U sample may require additional reads to distinguish it from HLS. DNS, redirects and blocking reads can exceed the requested timeout; this is not a strict deadline. Format detection is heuristic, not playback validation.

يحدد الخيار `--timeout 8` مهلة عمليات الاتصال بالثواني، وليس حدًا إجماليًا صارمًا. تجمع الأداة أجزاء العينة حتى 8192 بايت لتمييز HLS عن M3U. اكتشاف النوع تقريبي ولا يثبت إمكانية التشغيل أو انتهاء الاشتراك. الاختبارات تستخدم بيانات اصطناعية دون روابط خاصة.
