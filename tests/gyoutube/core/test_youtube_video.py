import unittest

from gyoutube.core.youtube_video import YouTubeVideo


class TestParseVideoUrl(unittest.TestCase):

    def test_long_form_ignore_parameters(self):
        for s in (
            'https://www.youtube.com/watch?v=Xj0pLDZeQTA&t=1s',
            'www.youtube.com/watch?v=Xj0pLDZeQTA&t=1s',
            'youtube.com/watch?v=Xj0pLDZeQTA&t=1s'
        ):
            err, vid = YouTubeVideo.from_string(s)
            self.assertFalse(err)
            self.assertEqual('https://www.youtube.com/watch?v=Xj0pLDZeQTA', vid.video_url)

    def test_long_form_ignore_playlist_params(self):
        for s, video_id in [
            ('https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'dQw4w9WgXcQ'),
            ('https://www.youtube.com/watch?v=7EmboKQH8lM&t=271s', '7EmboKQH8lM'),
            ('https://www.youtube.com/watch?v=ThZPXbEtNsE&list=PLPpgDoSBYYWgAsFdt3AsvyblUk04qkEob', 'ThZPXbEtNsE'),
        ]:
            err, vid = YouTubeVideo.from_string(s)
            self.assertFalse(err)
            self.assertEqual(f'https://www.youtube.com/watch?v={video_id}', vid.video_url)

    def test_short_form_ignore_parameters(self):
        for s in (
            'https://youtu.be/Xj0pLDZeQTA',
            'youtu.be/Xj0pLDZeQTA',
            'https://youtu.be/Xj0pLDZeQTA?si=XXXXXXXXXXXXXXXX&t=2',
            'youtu.be/Xj0pLDZeQTA?si=XXXXXXXXXXXXXXXX&t=2'
        ):
            err, vid = YouTubeVideo.from_string(s)
            self.assertFalse(err)
            self.assertEqual('https://www.youtube.com/watch?v=Xj0pLDZeQTA', vid.video_url)
