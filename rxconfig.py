import reflex as rx

config = rx.Config(
    app_name="holding_control_tower",
    app_module_import="app_main",
    telemetry_enabled=False,
    frontend_port=3000,
    backend_port=8000,
    plugins=[
        rx.plugins.RadixThemesPlugin(
            theme=rx.theme(
                appearance="inherit",
                accent_color="blue",
                gray_color="slate",
                radius="medium",
                scaling="100%",
            )
        ),
        rx.plugins.SitemapPlugin(),
    ],
)
