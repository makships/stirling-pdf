import unittest

from launcher.stirling_launch import (
    LaunchError,
    binding_matches,
    choose_ipv4,
    launch,
    page_url,
    should_reuse,
)


class ChooseIpv4Tests(unittest.TestCase):
    def test_picks_the_up_adapter_that_has_a_gateway(self):
        chosen = choose_ipv4(
            [
                {"address": "10.0.0.8", "up": False, "gateway": "10.0.0.1"},
                {"address": "192.168.1.20", "up": True, "gateway": None},
                {"address": "192.168.1.44", "up": True, "gateway": "192.168.1.1"},
            ]
        )
        self.assertEqual(chosen, "192.168.1.44")

    def test_raises_when_no_adapter_can_reach_the_network(self):
        with self.assertRaises(LaunchError):
            choose_ipv4([{"address": "192.168.1.20", "up": True, "gateway": None}])


class PageUrlTests(unittest.TestCase):
    def test_builds_the_stirling_page_url(self):
        self.assertEqual(page_url("192.168.1.44"), "http://192.168.1.44:18766/")


class ReuseTests(unittest.TestCase):
    def test_reuses_a_healthy_container_published_on_the_current_address(self):
        self.assertTrue(
            should_reuse(
                running=True,
                health="healthy",
                host_ip="192.168.1.44",
                host_port="18766",
                current_ip="192.168.1.44",
            )
        )

    def test_does_not_reuse_a_container_published_on_an_old_address(self):
        self.assertFalse(
            should_reuse(
                running=True,
                health="healthy",
                host_ip="192.168.1.44",
                host_port="18766",
                current_ip="192.168.1.90",
            )
        )

    def test_binding_matches_only_the_current_address_and_port(self):
        self.assertTrue(binding_matches("192.168.1.44", "18766", "192.168.1.44"))
        self.assertFalse(binding_matches("192.168.1.44", "18766", "192.168.1.90"))
        self.assertFalse(binding_matches("192.168.1.44", "8080", "192.168.1.44"))


class FakeRuntime:
    def __init__(self, *, engine_ready=True, container=None, ip="192.168.1.44"):
        self.engine_ready = engine_ready
        self.container = container
        self.ip = ip
        self.started_docker = False
        self.recreated = False
        self.opened = []

    def current_ip(self):
        return self.ip

    def docker_ready(self):
        return self.engine_ready

    def start_docker_desktop(self):
        self.started_docker = True
        self.engine_ready = True

    def wait_for_docker(self):
        if not self.engine_ready:
            raise LaunchError("Docker Desktop did not start.")

    def inspect(self):
        return self.container

    def recreate(self, ip):
        self.recreated = True
        self.container = {
            "running": True,
            "health": "healthy",
            "host_ip": ip,
            "host_port": "18766",
        }

    def wait_until_ready(self, ip):
        if not self.container or self.container.get("health") != "healthy":
            raise LaunchError("Stirling PDF did not become ready.")

    def open_browser(self, url):
        self.opened.append(url)


class LaunchTests(unittest.TestCase):
    def test_starts_docker_desktop_when_the_engine_is_down(self):
        runtime = FakeRuntime(engine_ready=False)
        url = launch(runtime)
        self.assertTrue(runtime.started_docker)
        self.assertTrue(runtime.recreated)
        self.assertEqual(url, "http://192.168.1.44:18766/")
        self.assertEqual(runtime.opened, [url])

    def test_opens_the_browser_without_recreating_a_ready_container(self):
        runtime = FakeRuntime(
            container={
                "running": True,
                "health": "healthy",
                "host_ip": "192.168.1.44",
                "host_port": "18766",
            }
        )
        url = launch(runtime)
        self.assertFalse(runtime.started_docker)
        self.assertFalse(runtime.recreated)
        self.assertEqual(runtime.opened, [url])

    def test_recreates_the_container_when_the_pc_address_changed(self):
        runtime = FakeRuntime(
            ip="192.168.1.90",
            container={
                "running": True,
                "health": "healthy",
                "host_ip": "192.168.1.44",
                "host_port": "18766",
            },
        )
        url = launch(runtime)
        self.assertTrue(runtime.recreated)
        self.assertEqual(url, "http://192.168.1.90:18766/")
        self.assertEqual(runtime.opened, [url])


if __name__ == "__main__":
    unittest.main()

