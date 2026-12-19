import unittest

from .base_test_case import BaseTestCase


class TestFormats(BaseTestCase):
    def _test_with_format(self, output_format, extension):
        self.openTestVideoFile(self.createVideo())
        self.encodeClip(0, 1, options={"output_format": output_format,
                                      "output_template": "format"})
        self.assertGreater((self.tempdir / ("format." + extension)).stat().st_size, 0)

    def test_webm_vp9(self):
        self._test_with_format("webm-vp9", "webm")

    def test_avc(self):
        self._test_with_format("avc", "mp4")

    @unittest.skip("Our video fixture has no audio track.")
    def test_mp3(self):
        self._test_with_format("mp3", "mp3")

    def test_gif(self):
        self._test_with_format("gif", "gif")

    def test_webp_crf_affects_output_size(self):
        # Regression test: the WebP format used to pass CRF as qscale,
        # which libwebp ignores, so CRF had no effect on the output.
        # A lower CRF (higher quality) must produce a larger file.
        codecs = self.runTool("mpv", "--no-config", "--scripts-clr", "--ovc=help")
        if b"libwebp" not in codecs:
            self.skipTest("This mpv build does not include the libwebp encoder")

        self.openTestVideoFile(self.createVideo())
        sizes = {}
        for name, crf in (("webp-low-crf", 2), ("webp-high-crf", 36)):
            self.encodeClip(0, 1, options={"output_format": "webp", "crf": crf,
                                           "output_template": name})
            output = self.tempdir / (name + ".webp")
            sizes[crf] = output.stat().st_size
            self.assertGreater(sizes[crf], 0)
            # ffmpeg's webp demuxer cannot probe every animated WebP mpv
            # writes, so check the RIFF/WEBP signature instead of decoding.
            header = output.read_bytes()[:12]
            self.assertEqual(header[:4], b"RIFF")
            self.assertEqual(header[8:], b"WEBP")
        self.assertGreater(sizes[2], sizes[36],
                           f"CRF 2 webp ({sizes[2]} bytes) should be larger "
                           f"than CRF 36 webp ({sizes[36]} bytes)")
