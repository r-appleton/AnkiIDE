from PySide6.QtCore import QObject


class Singleton(type):
    @property
    def instance(cls):
        if not hasattr(cls, '_instance'):
            # noinspection PyAttributeOutsideInit
            cls._instance = cls()
        return cls._instance


# for singletons that also inherit from QObject
class QtSingleton(Singleton, type(QObject)):
    pass
