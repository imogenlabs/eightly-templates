# ShinySDR starting configuration: a simulated radio, so the web interface comes up
# without any receiver attached. Add your own device (RTL-SDR, HackRF, ...) here.
# Manual: https://shinysdr.switchb.org/manual/configuration
from shinysdr.plugins.simulate import SimulatedDevice

config.devices.add(u'sim', SimulatedDevice())

config.serve_web(
    http_endpoint='tcp:8100',
    ws_endpoint='tcp:8101',
    root_cap=None,
    title='ShinySDR')
