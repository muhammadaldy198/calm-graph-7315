"""Fixture tests: run main.py as the grader does, on temp input/output dirs. python3 test_entry.py"""
import os, subprocess, sys, tempfile, unittest, itertools, random

HERE = os.path.dirname(os.path.abspath(__file__))


def run_main(text):
    with tempfile.TemporaryDirectory() as td:
        i, o = os.path.join(td, 'in'), os.path.join(td, 'out'); os.makedirs(i)
        with open(os.path.join(i, 't1.in'), 'w') as f: f.write(text)
        env = dict(os.environ, MVC_INPUT_DIR=i, MVC_OUTPUT_DIR=o)
        subprocess.run([sys.executable, '-P', '-s', os.path.join(HERE, 'main.py')], env=env, check=True,
                       stdin=subprocess.DEVNULL)
        with open(os.path.join(o, 't1.out')) as f: return f.read()


def batch(graphs):
    lines = [str(len(graphs))]
    for n, E in graphs: lines += [f'{n} {len(E)}'] + [f'{u} {v}' for u, v in E]
    return '\n'.join(lines) + '\n'


def brute(n, E):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if all(u in S or v in S for u, v in E): return k


K40 = [(u, v) for u in range(40) for v in range(u + 1, 40)]


class EntryTest(unittest.TestCase):
    def check(self, graphs, expected):
        self.assertEqual(run_main(batch(graphs)), ''.join(f'{x}\n' for x in expected))

    def test_sample(self):  # C5, K4, P4
        self.check([(5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]),
                    (4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]), (4, [(0, 1), (1, 2), (2, 3)])], [3, 3, 2])

    def test_empty_and_isolated(self):
        self.check([(1, []), (2, []), (40, []), (40, [(7, 39)]), (2, [(1, 0)])], [0, 0, 0, 1, 1])

    def test_duplicates_and_complete(self):
        dup = K40 + [(v, u) for u, v in K40]  # 1560 lines, every edge twice
        p6 = [(i, i + 1) for i in range(5)] * 3
        self.check([(40, dup), (40, K40), (6, p6), (39, [(u, v) for u, v in K40 if v < 39])], [39, 39, 3, 38])

    def test_high_vertices(self):  # vertices >= 32 must not be dropped
        self.check([(40, [(i, i + 1) for i in range(39)]), (40, [(39, i) for i in range(39)])], [20, 1])

    def test_structured(self):  # Petersen 6, C40 20, crown(20) 20, K_{20,20} 20, 13 triangles 26
        pet = [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
        crown = [(i, 20 + j) for i in range(20) for j in range(20) if i != j]
        tri = [(3 * t + a, 3 * t + b) for t in range(13) for a, b in ((0, 1), (1, 2), (0, 2))]
        self.check([(10, pet), (40, [(i, (i + 1) % 40) for i in range(40)]), (40, crown),
                    (40, [(i, 20 + j) for i in range(20) for j in range(20)]), (39, tri)], [6, 20, 20, 20, 26])

    def test_random_vs_brute(self):
        r = random.Random(5); gs = []
        for _ in range(64):
            n = r.randint(1, 11); gs.append((n, [(u, v) for u in range(n) for v in range(n) if u != v and r.random() < .2]))
        self.check(gs, [brute(n, E) for n, E in gs])


if __name__ == '__main__':
    unittest.main()
