import pandas as pd
import numpy as np

def analyze_consumption(df):
    insights = {
        "summary": {},
        "patterns": {},
        "outliers": [],
        "recommendations": []
    }
    
    total_kwh = df["energy_kwh"].sum()
    avg_power = df["power"].mean()
    max_power = df["power"].max()
    
    insights["summary"] = {
        "total_energy_kwh": round(total_kwh, 2),
        "avg_power_watts": round(avg_power, 2),
        "max_power_watts": round(max_power, 2),
        "estimated_cost_rupees": round(total_kwh * 8.5, 2)
    }
    
    df["hour"] = df["timestamp"].dt.hour
    peak_hour = df.groupby("hour")["power"].mean().idxmax()
    
    insights["patterns"]["peak_usage_hour"] = peak_hour
    
    appliance_breakdown = {}
    for appliance in df["appliance_name"].unique():
        appliance_data = df[df["appliance_name"] == appliance]
        appliance_breakdown[appliance] = {
            "total_kwh": round(appliance_data["energy_kwh"].sum(), 2),
            "avg_power_watts": round(appliance_data["power"].mean(), 2),
            "percentage": round(appliance_data["energy_kwh"].sum() / total_kwh * 100, 1)
        }
    
    insights["patterns"]["appliance_breakdown"] = appliance_breakdown
    insights["patterns"]["room_breakdown"] = df.groupby("room_name")["energy_kwh"].sum().to_dict()
    
    power_threshold = avg_power + 2 * df["power"].std()
    outliers = df[df["power"] > power_threshold]
    
    for _, outlier in outliers.head(5).iterrows():
        insights["outliers"].append({
            "timestamp": outlier["timestamp"].isoformat(),
            "power_watts": round(outlier["power"], 2),
            "appliance": outlier["appliance_name"]
        })
    
    # Generate recommendations
    recommendations = []
    recommendations.append({
        "text": f"Shift high-energy usage from peak hour ({peak_hour}:00) to off-peak hours",
        "priority": "high",
        "saving_kwh": total_kwh * 0.12,
        "saving_rupees": total_kwh * 0.12 * 8.5
    })
    
    if appliance_breakdown:
        top_appliance = max(appliance_breakdown.items(), key=lambda x: x[1]["total_kwh"])
        if top_appliance[1]["percentage"] > 30:
            recommendations.append({
                "text": f"{top_appliance[0]} consumes {top_appliance[1]['percentage']}% of energy. Consider energy-efficient model",
                "priority": "high",
                "saving_kwh": top_appliance[1]["total_kwh"] * 0.2,
                "saving_rupees": top_appliance[1]["total_kwh"] * 0.2 * 8.5
            })
    
    recommendations.append({
        "text": "Set AC to 24-26°C instead of lower temperatures - saves 3-5% per degree",
        "priority": "medium",
        "saving_kwh": total_kwh * 0.08,
        "saving_rupees": total_kwh * 0.08 * 8.5
    })
    
    insights["recommendations"] = recommendations
    return insights