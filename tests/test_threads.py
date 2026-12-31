"""`normalize` from several threads gives the output of the serial run."""
import threading
from concurrent.futures import ThreadPoolExecutor

from text2spoken import SayAs, normalize

JOBS = [
    ("Dr Smith paid £3.50 for 2 tickets.", "en-GB", None),
    ("O Dr. Silva pagou 3,50 € às 19:30.", "pt-PT", None),
    ("Sono le 14:30 e ho 2 mele.", "it-IT", None),
    ("Il a payé 3,50 € pour 2 billets.", "fr-FR", None),
    ("Er zahlte 3,50 € für 2 Karten.", "de-DE", None),
    ("Pagó 3,50 € por 2 entradas.", "es-ES", None),
    ("1234", "en-GB", SayAs(interpret_as="digits")),
    ("19:30:05", "en-GB", SayAs(interpret_as="time", format="hms24")),
]
THREADS = 16
ROUNDS = 5


def read(job):
    text, tag, say_as = job
    return normalize(text, tag, say_as=say_as)


def test_threads_give_the_serial_output():
    serial = [read(job) for job in JOBS]
    start = threading.Barrier(THREADS)

    def loop(_):
        start.wait()
        return [[read(job) for job in JOBS] for _ in range(ROUNDS)]

    with ThreadPoolExecutor(max_workers=THREADS) as pool:
        results = list(pool.map(loop, range(THREADS)))
    assert all(rounds == [serial] * ROUNDS for rounds in results)
