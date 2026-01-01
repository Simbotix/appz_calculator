import frappe
from frappe import _


@frappe.whitelist(allow_guest=True)
def get_settings():
    """Get public settings"""
    settings = frappe.get_single("AppZ Settings")
    return {
        "btc_discount_pct": settings.btc_discount_pct or 40,
        "inr_discount_pct": settings.inr_discount_pct or 30,
        "yearly_free_months": settings.yearly_free_months or 2,
        "checkout_url": settings.checkout_url or "https://simbotix.com/checkout",
        "included_features": (settings.included_features or "").split("\n"),
        "company_name": settings.company_name or "Simbotix"
    }


@frappe.whitelist(allow_guest=True)
def get_tiers():
    """Get all enabled server tiers"""
    tiers = frappe.get_all(
        "Server Tier",
        filters={"enabled": 1},
        fields=[
            "product_code",
            "display_name",
            "vcpu",
            "ram_gb",
            "storage_gb",
            "bandwidth_tb",
            "storage_type",
            "monthly_price",
            "yearly_price",
            "support_level"
        ],
        order_by="sort_order asc, monthly_price asc"
    )
    
    settings = get_settings()
    btc_discount = settings.get("btc_discount_pct", 40)
    inr_discount = settings.get("inr_discount_pct", 30)
    
    for tier in tiers:
        # Calculate discounted prices
        monthly = tier["monthly_price"]
        yearly = tier["yearly_price"]
        
        tier["btc_monthly"] = round(monthly * (1 - btc_discount / 100), 2)
        tier["btc_yearly"] = round(yearly * (1 - btc_discount / 100), 2)
        tier["inr_monthly"] = round(monthly * (1 - inr_discount / 100), 2)
        tier["inr_yearly"] = round(yearly * (1 - inr_discount / 100), 2)
        
        # Best deal: yearly + BTC
        tier["best_monthly"] = round(tier["btc_yearly"] / 12, 2)
    
    return tiers


@frappe.whitelist(allow_guest=True)
def get_price(product_code, billing="monthly", currency="USD"):
    """Calculate price for a specific configuration"""
    
    tier = frappe.get_doc("Server Tier", product_code)
    settings = get_settings()
    
    # Base price
    if billing == "yearly":
        base_price = tier.yearly_price
        period = "year"
    else:
        base_price = tier.monthly_price
        period = "month"
    
    # Currency discount
    if currency == "BTC":
        discount_pct = settings["btc_discount_pct"]
    elif currency == "INR":
        discount_pct = settings["inr_discount_pct"]
    else:
        discount_pct = 0
    
    discount_amount = base_price * (discount_pct / 100)
    final_price = base_price - discount_amount
    
    # Calculate effective monthly for yearly
    if billing == "yearly":
        effective_monthly = final_price / 12
    else:
        effective_monthly = final_price
    
    return {
        "product_code": tier.product_code,
        "display_name": tier.display_name,
        "specs": {
            "vcpu": tier.vcpu,
            "ram_gb": tier.ram_gb,
            "storage_gb": tier.storage_gb,
            "bandwidth_tb": tier.bandwidth_tb,
            "storage_type": tier.storage_type
        },
        "support_level": tier.support_level,
        "billing": billing,
        "currency": currency,
        "base_price": base_price,
        "discount_pct": discount_pct,
        "discount_amount": round(discount_amount, 2),
        "final_price": round(final_price, 2),
        "effective_monthly": round(effective_monthly, 2),
        "period": period,
        "included": settings["included_features"]
    }


@frappe.whitelist(allow_guest=True)
def get_checkout_url(product_code, billing="monthly", currency="USD", region="Europe"):
    """Generate checkout URL"""
    
    settings = get_settings()
    base_url = settings["checkout_url"]
    
    params = {
        "product": "concierge",
        "code": product_code,
        "billing": billing,
        "currency": currency,
        "region": region
    }
    
    query = "&".join([f"{k}={v}" for k, v in params.items()])
    return f"{base_url}?{query}"
