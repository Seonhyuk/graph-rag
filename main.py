import asyncio

from app.infrastructure import container


async def main():
    container.init()
    await container.startup()


if __name__ == "__main__":
    asyncio.run(main())
