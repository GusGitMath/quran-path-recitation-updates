import unittest
import update

AYAT = [7,286,200,176,120,165,206,75,129,109,123,111,43,52,99,128,111,110,98,135,112,78,118,64,77,227,93,88,69,60,34,30,
        73,54,45,83,182,88,75,85,54,53,89,59,37,35,38,29,18,45,60,49,62,55,78,96,29,22,24,13,14,11,11,18,12,12,30,52,52,
        44,28,28,20,56,40,31,50,40,46,42,29,19,36,25,22,17,19,26,30,20,15,21,11,8,8,19,5,8,8,11,11,8,3,9,5,4,7,3,6,3,5,
        4,5,6]


def records(number, **changed):
    folder = update.RECITATIONS[number]
    prefix = "//" if folder.startswith("mirrors") else ""
    return [{"record_type": "audio_file", "verse_key": "%d:%d" % (s, a),
             "url": changed.get("v%03d%03d" % (s, a), "%s%s/%03d%03d.mp3" % (prefix, folder, s, a))}
            for s, n in enumerate(AYAT, 1) for a in range(1, n + 1)] + [{"record_type": "audio_segment", "id": 1}]


ALL = {n: n for n in update.RECITATIONS}


class Tests(unittest.TestCase):
    def test_nothing_changed(self):
        feed = update.build(ALL, records)
        self.assertEqual(set(feed["recitations"]), {str(n) for n in ALL} | set(update.UNLISTED))
        self.assertTrue(all(e == {"available": True} for e in feed["recitations"].values()))

    def test_a_full_address_to_the_same_file_has_not_moved(self):
        same = "https://audio.qurancdn.com/Alafasy/mp3/002255.mp3"
        self.assertEqual(update.moved(7, records(7, v002255=same)), {})

    def test_a_moved_verse(self):
        self.assertEqual(update.moved(7, records(7, v002255="Alafasy/v2/002255.mp3")),
                         {"002255": "https://audio.qurancdn.com/Alafasy/v2/002255.mp3"})

    def test_a_withdrawn_recitation(self):
        feed = update.build({n: n for n in ALL if n != 7}, records)
        self.assertEqual(feed["recitations"]["7"], {"available": False})

    def test_one_they_asked_to_have_removed(self):
        update.REMOVED = {"ghamdi", "7"}
        try:
            feed = update.build(ALL, records)["recitations"]
        finally:
            update.REMOVED = set()
        self.assertEqual([k for k in feed if not feed[k]["available"]], ["7", "ghamdi"])

    def test_unclear_answers_publish_nothing(self):
        for available, fetch in [({}, records), (ALL, lambda n: []), (ALL, lambda n: records(n)[5:]),
                                 (ALL, lambda n: [{"record_type": "audio_file", "id": 1}])]:
            with self.assertRaises(update.Stop):
                update.build(available, fetch)


if __name__ == "__main__":
    unittest.main()
