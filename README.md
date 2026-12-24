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

- Complete HLS responses are structurally inspected up to 64 KiB; oversized responses are flagged. Referenced segments are never fetched or printed.

- MPEG-TS samples report complete aligned packets, sync losses and trailing bytes. Samples are bounded to 8192 bytes and include continuity-counter errors, duplicate and damaged packets, and declared discontinuities. These are sample-level diagnostics, not proof of sustained playback.

## Limitations

Early development: signature detection is not playback validation. HLS segments, subscription expiration and sustained reliability are not yet checked. Socket timeouts are not total deadlines.

## Contributing

Report reproducible issues with synthetic streams and sanitized logs. Never publish credentials or private stream URLs. Tests should use local fixtures rather than third-party services.

## العربية

أداة مجانية مفتوحة المصدر لفحص روابط البث المصرح بها وقياس زمن الاستجابة. المشروع في مرحلة تطوير أولية ولا يضمن صلاحية الاشتراك أو استمرار التشغيل. راجع USAGE.md.

عند اكتشاف HLS تُحلّل القائمة المكتملة حتى 64 كيلوبايت، دون جلب روابط المقاطع أو عرضها. لا يثبت ذلك قابلية التشغيل أو استمرارية البث، ولا تزال المهلة الإجمالية الصارمة غير مضمونة.

تعرض عينات MPEG-TS عدد الحزم المكتملة وأخطاء التزامن والبايتات المتبقية؛ وتحلل أخطاء عدادات الاستمرارية والحزم المكررة والتالفة والانقطاعات المعلنة ضمن عينة لا تتجاوز 8192 بايت. لا تثبت هذه النتائج استمرار التشغيل.

License: MIT.


### HLS master playlist validation / التحقق من قائمة HLS الرئيسية

Each `#EXT-X-STREAM-INF` entry must be followed by a variant URI on the next nonempty line; otherwise inspection reports `missing_variant`. This is a structural check only: variant URLs are not fetched and playback is not verified.

يجب أن يلي كل وسم `#EXT-X-STREAM-INF` رابط قائمة فرعية في السطر غير الفارغ التالي، وإلا تظهر نتيجة `missing_variant`. هذا فحص بنيوي فقط، ولا يتم الاتصال بالروابط الفرعية أو إثبات قابلية التشغيل.

### MPEG-TS duplicate diagnostics / تشخيص تكرار الحزم

For each PID, one byte-identical payload packet repetition is tolerated; further consecutive identical repetitions count as both duplicates and continuity errors. This sample heuristic does not establish playback reliability.

لكل PID يُسمح بتكرار واحد لحزمة حمولة متطابقة بايتياً؛ ويُحسب كل تكرار متتالٍ إضافي ضمن الحزم المكررة وأخطاء الاستمرارية معاً. هذا تشخيص للعينة وليس إثباتاً لاستقرار التشغيل.
