# XTREME Stream Checker

A small MIT-licensed Python CLI for inspecting authorized HTTP streams. No external dependencies.

## Quick start

```sh
python stream_checker.py --workers 4 https://example.com/stream.m3u8
python -m unittest -v
```

Replace the example URL with a stream you are authorized to inspect. Output is JSON Lines, indexed by input order, without printing input URLs.

## Current capabilities

- Concurrent HTTP requests and response-header latency measurement.
- Bounded sample inspection for HLS, M3U and MPEG-TS signatures.
- Error reporting and local HTTP integration tests.

## Limitations

Early development: signature detection is not playback validation. HLS segments, subscription expiration and sustained reliability are not yet checked. Socket timeouts are not total deadlines.

## Contributing

Report reproducible issues with synthetic streams and sanitized logs. Never publish credentials or private stream URLs. Tests should use local fixtures rather than third-party services.

## العربية

أداة مجانية مفتوحة المصدر لفحص روابط البث المصرح بها وقياس زمن الاستجابة. المشروع في مرحلة تطوير أولية ولا يضمن صلاحية الاشتراك أو استمرار التشغيل. راجع USAGE.md.

License: MIT.

## Offline HLS validation

The standalone `hls_inspect.inspect_playlist` helper accepts playlist bytes (up to 64 KiB). It checks the header, finite nonnegative segment durations, and whether each `EXT-X-STREAM-INF` tag is followed by a variant URI. A missing variant returns `missing_variant`. It does not fetch variant or segment URIs, verify playback, or establish subscription expiry. A successful structural check is not proof of stream availability.

### التحقق المحلي من HLS

تستقبل الدالة `hls_inspect.inspect_playlist` محتوى القائمة بحجم لا يتجاوز 64 KiB. تتحقق من الترويسة ومدد المقاطع ومن وجود رابط بعد كل وسم `EXT-X-STREAM-INF`. عند غياب الرابط تعيد `missing_variant`. لا تتصل الدالة بالروابط ولا تتحقق من تشغيل البث أو انتهاء الاشتراك. نجاح فحص البنية لا يعني أن البث متاح.
