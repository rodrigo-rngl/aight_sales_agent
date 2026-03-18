import asyncio
from concurrent.futures import ThreadPoolExecutor

_executor = ThreadPoolExecutor(max_workers=4)


def run_async_use_case_app(coroutine):
    """
    Executa uma coroutine async em um thread separado, criando um event loop novo.
    Evita conflito com loops já rodando (Streamlit/Jupyter/etc).
    """
    future = _executor.submit(asyncio.run, coroutine)
    return future.result()


'''
    try:
        loop = asyncio.get_running_loop()

    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    return loop.run_until_complete(coroutine)
'''
