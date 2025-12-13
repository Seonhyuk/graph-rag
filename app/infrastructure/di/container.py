from app.infrastructure.di.providers import Providers


class Container:
    _instance: "Container" = None

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._providers: Providers | None = None
            self._initialized = True

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def init(self):
        self._providers = Providers()

    @property
    def providers(self) -> Providers:
        if self._providers is None:
            raise RuntimeError("Container not initialized. Call init() first.")
        return self._providers

    async def startup(self):
        await self.providers.startup()

    async def shutdown(self):
        await self.providers.shutdown()


container = Container()
