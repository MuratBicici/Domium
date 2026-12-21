"""A Windows without Windows, for the tests: nothing is opened, the computer is not locked or switched off."""

import time


class FakeBackend:
    def __init__(self, apps=(), seed=None, recent=(), folders=None, battery=False):
        self._apps, self._seed, self._recent = list(apps), dict(seed or {}), list(recent)
        self.folders = folders or {}
        self.battery = battery
        self.done: list[tuple] = []
        self.picked = ""

    def apps(self):
        return list(self._apps)

    def usage_seed(self):
        return dict(self._seed)

    def recent_files(self):
        return list(self._recent)

    def folder_contents(self, path):
        return self.folders.get(path)

    def on_battery(self):
        return self.battery

    def pick_folder(self, title):
        return self.picked

    def picture(self, name, icon_only=True):
        return None

    def open(self, target):
        self.done.append(("open", target))

    def run(self, arguments):
        self.done.append(("run", list(arguments)))

    def power(self, kind):
        self.done.append(("power", kind))


def ago(seconds):
    return time.time() - seconds
