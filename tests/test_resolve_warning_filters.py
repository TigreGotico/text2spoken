"""`resolve` must not change the process-wide warning filters (issue 919)."""
import threading
import warnings

from text2spoken import NormalizationParams, normalize
from text2spoken.core import language
from text2spoken.core.say_as import SayAs


def test_resolve_leaves_the_warning_filters_of_other_threads(monkeypatch):
    inside, release = threading.Event(), threading.Event()
    real, calls = language._effective, []

    def hooked(*args, **kwargs):
        calls.append(1)
        if len(calls) == 2:
            inside.set()
            release.wait(5)
        return real(*args, **kwargs)

    monkeypatch.setattr(language, "_effective", hooked)
    worker = threading.Thread(target=lambda: normalize(
        "14:30", "en-US", NormalizationParams(clock=None), say_as=SayAs(interpret_as="time", format="hms24")))
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        before = list(warnings.filters)
        worker.start()
        try:
            assert inside.wait(5)
            assert warnings.filters == before
            try:
                warnings.warn("a warning of the main thread", UserWarning)
            except UserWarning:
                raised = True
            else:
                raised = False
        finally:
            release.set()
            worker.join()
        assert raised
        assert warnings.filters == before


def test_resolve_warns_once_for_an_unhonoured_parameter_with_a_say_as():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        normalize("14:30", "en-US", NormalizationParams(scale="long"), say_as=SayAs(interpret_as="time", format="hms24"))
    assert [str(w.message) for w in caught] == ["'en-US' cannot produce scale='long'; 'short' applies"]
