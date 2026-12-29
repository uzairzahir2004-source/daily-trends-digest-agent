class ContentIdeas:
    def for_article(self, article, brand_name="TechPulse AI"):
        category = article["category"]
        headline = f"{brand_name} Watch: {article['title']}"
        platform = "LinkedIn" if category in ("Policy and Regulation", "Business and Startups",
                                               "Artificial Intelligence") else "X"
        if category in ("Consumer Technology", "Software Development"):
            platform = "Instagram"
        tags = {
            "Artificial Intelligence": ["#AI", "#ArtificialIntelligence", "#TechTrends"],
            "Cybersecurity": ["#Cybersecurity", "#InfoSec", "#TechNews"],
            "Semiconductors": ["#Semiconductors", "#Chips", "#Hardware"],
            "Consumer Technology": ["#ConsumerTech", "#Devices", "#Innovation"],
            "Software Development": ["#Developer", "#Programming", "#OpenSource"],
            "Business and Startups": ["#Startups", "#Innovation", "#TechBusiness"],
            "Policy and Regulation": ["#TechPolicy", "#Regulation", "#DigitalPolicy"],
        }.get(category, ["#Technology", "#TechNews", "#Innovation"])
        explanation = (
            f"Turn this {category} development into a plain-language explainer: "
            "show what happened, why it matters to professionals, and invite the audience "
            "to discuss its practical impact."
        )
        return {
            "topic": f"{category}: {article['title']}",
            "headline": headline,
            "explanation": explanation,
            "platform": platform,
            "hashtags": tags,
        }

