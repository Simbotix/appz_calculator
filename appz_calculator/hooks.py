app_name = "appz_calculator"
app_title = "AppZ Calculator"
app_publisher = "Simbotix"
app_description = "Server pricing calculator for AppZ Concierge"
app_email = "hello@simbotix.com"
app_license = "MIT"
app_icon = "octicon octicon-server"
app_color = "#10b981"

required_apps = ["frappe"]

fixtures = [
    {"doctype": "Server Tier"},
    {"doctype": "AppZ Settings"},
]

website_route_rules = [
    {"from_route": "/calculator", "to_route": "calculator"},
]

doc_events = {}
scheduler_events = {}

jinja = {
    "methods": [
        "appz_calculator.api.get_tiers",
        "appz_calculator.api.get_settings",
    ]
}
