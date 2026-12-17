import unittest
from report import FIELDS, render, template, validate


def example(role='euler', **changes):
    data = template(role, 'E01-01', 'a'*40)
    data.update(revision='b'*40, utc='2026-12-17T12:00:00Z', status='inconclusive',
                coverage=['shared'], cpu_seconds=20, gpu_seconds=0, model_turns=1,
                **dict.fromkeys(FIELDS, 'Synthetic test only'))
    data.update(changes)
    return data


class Reports(unittest.TestCase):
    def test_full_hash_lengths(self):
        for n in (40, 64):
            validate(example(base="a"*n, revision="b"*n))
        for n in (39, 41, 63, 65):
            with self.assertRaises(ValueError):
                validate(example(base="a"*n))

    def test_blank_template(self):
        with self.assertRaises(ValueError):
            validate(template('euler', 'E01-01', 'a'*40))

    def test_bad_inputs(self):
        for field, value in [('cpu_seconds', -1), ('gpu_seconds', 0.5), ('utc', 'soon'),
                             ('status', 'safe'), ('coverage', []), ('opinion', 'a\nb'),
                             ('revision', 'short'), ('extra', 'surprise')]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate(example(**{field: value}))

    def test_wrong_pair(self):
        for other in [example(), example('ribeiro', batch='E01-02'),
                      example('ribeiro', base='d'*40)]:
            with self.assertRaises(ValueError):
                render([example(), other])

    def test_missing_peer(self):
        self.assertIn('Awaiting ribeiro', render([example()]))

    def test_accounting(self):
        pair = [example(), example('ribeiro')]
        self.assertIn('CPU 40s', render(pair))
        self.assertEqual(render(pair), render(pair[::-1]))
        self.assertNotIn('REVIEW REQUIRED', render(pair))
        for change in [dict(cpu_seconds=1441), dict(gpu_seconds=1), dict(model_turns=3)]:
            self.assertIn('REVIEW REQUIRED', render([example(**change)]))

    def test_mail_omits_detail(self):
        draft = render([example(evidence='verbose')], mail=True)
        self.assertTrue(draft.startswith('Subject: [POY] E01-01'))
        self.assertNotIn('verbose', draft)


if __name__ == '__main__':
    unittest.main()
