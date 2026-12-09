from fastapi import FastAPI

app = FastAPI(title='BEV development API')


@app.get('/status')
def status() -> dict[str, str | bool]:
    """Build capabilities, not live vehicle health."""
    return {'hardware_command_support': False, 'live_telemetry': False,
            'profile': 'development'}
