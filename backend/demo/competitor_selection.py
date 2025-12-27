import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import random
import os
from typing import Dict, List, Any
from xray.core import XRayContext


MOCK_PRODUCTS = [
    {"asin": "B0COMP01", "title": "HydroFlask 32oz Wide Mouth", "price": 44.99, "rating": 4.5, "reviews": 8932, "category": "Sports & Outdoors"},
    {"asin": "B0COMP02", "title": "Yeti Rambler 26oz", "price": 34.99, "rating": 4.4, "reviews": 5621, "category": "Sports & Outdoors"},
    {"asin": "B0COMP03", "title": "Generic Water Bottle", "price": 8.99, "rating": 3.2, "reviews": 45, "category": "Sports & Outdoors"},
    {"asin": "B0COMP04", "title": "Stanley Adventure Quencher 30oz", "price": 35.00, "rating": 4.3, "reviews": 4102, "category": "Sports & Outdoors"},
    {"asin": "B0COMP05", "title": "Replacement Lid for HydroFlask", "price": 12.99, "rating": 4.6, "reviews": 3421, "category": "Accessories"},
    {"asin": "B0COMP06", "title": "Water Bottle Carrier Bag with Strap", "price": 15.99, "rating": 4.1, "reviews": 892, "category": "Accessories"},
    {"asin": "B0COMP07", "title": "CamelBak Eddy+ 32oz", "price": 28.99, "rating": 4.2, "reviews": 5234, "category": "Sports & Outdoors"},
    {"asin": "B0COMP08", "title": "Nalgene Wide Mouth 32oz", "price": 14.99, "rating": 3.9, "reviews": 1234, "category": "Sports & Outdoors"},
    {"asin": "B0COMP09", "title": "Klean Kanteen Classic 27oz", "price": 32.99, "rating": 4.4, "reviews": 3456, "category": "Sports & Outdoors"},
    {"asin": "B0COMP10", "title": "S'well Stainless Steel 25oz", "price": 45.00, "rating": 4.5, "reviews": 6789, "category": "Sports & Outdoors"},
    {"asin": "B0COMP11", "title": "Contigo Autoseal 24oz", "price": 19.99, "rating": 4.0, "reviews": 2345, "category": "Sports & Outdoors"},
    {"asin": "B0COMP12", "title": "Takeya Actives 32oz", "price": 24.99, "rating": 4.1, "reviews": 1890, "category": "Sports & Outdoors"},
]


def generate_keywords(product_title: str, category: str, trace) -> List[str]:
    keywords = []
    
    title_lower = product_title.lower()
    
    if "stainless steel" in title_lower or "steel" in title_lower:
        keywords.append("stainless steel water bottle")
    
    if "insulated" in title_lower:
        keywords.append("insulated water bottle")
    
    if "32oz" in title_lower or "32 oz" in title_lower:
        keywords.append("32oz water bottle")
    
    if not keywords:
        keywords.append("water bottle")
        keywords.append(f"{category.lower()} water bottle")
    
    keywords.append("vacuum insulated bottle")
    
    trace.add_step(
        step_name="keyword_generation",
        input_data={
            "product_title": product_title,
            "category": category,
        },
        output_data={
            "keywords": keywords,
            "model": "gpt-4-simulated",
        },
        reasoning=f"Extracted key product attributes: material (stainless steel), capacity (32oz), feature (insulated) from title and category"
    )
    
    return keywords


def search_candidates(keywords: List[str], limit: int = 50, trace=None) -> List[Dict[str, Any]]:
    all_candidates = []
    
    for keyword in keywords:
        matching = [p for p in MOCK_PRODUCTS if any(word in p["title"].lower() for word in keyword.split())]
        all_candidates.extend(matching)
    
    seen_asins = set()
    unique_candidates = []
    for candidate in all_candidates:
        if candidate["asin"] not in seen_asins:
            unique_candidates.append(candidate)
            seen_asins.add(candidate["asin"])
    
    candidates = unique_candidates[:limit]
    
    if trace:
        trace.add_step(
            step_name="candidate_search",
            input_data={
                "keywords": keywords,
                "limit": limit,
            },
            output_data={
                "total_results": len(unique_candidates),
                "candidates_fetched": len(candidates),
                "candidates": candidates,
            },
            reasoning=f"Fetched top {len(candidates)} results by relevance; {len(unique_candidates)} total matches found"
        )
    
    return candidates


def apply_filters(
    candidates: List[Dict[str, Any]],
    reference_product: Dict[str, Any],
    trace
) -> List[Dict[str, Any]]:
    ref_price = reference_product["price"]
    min_price = ref_price * 0.5
    max_price = ref_price * 2.0
    min_rating = 3.8
    min_reviews = 100
    
    filters_applied = {
        "price_range": {"min": min_price, "max": max_price, "rule": "0.5x - 2x of reference price"},
        "min_rating": {"value": min_rating, "rule": "Must be at least 3.8 stars"},
        "min_reviews": {"value": min_reviews, "rule": "Must have at least 100 reviews"},
    }
    
    evaluations = []
    qualified_candidates = []
    
    for candidate in candidates:
        price_passed = min_price <= candidate["price"] <= max_price
        rating_passed = candidate["rating"] >= min_rating
        reviews_passed = candidate["reviews"] >= min_reviews
        
        filter_results = {
            "price_range": {
                "passed": price_passed,
                "detail": f"${candidate['price']:.2f} is {'within' if price_passed else 'outside'} ${min_price:.2f}-${max_price:.2f}"
            },
            "min_rating": {
                "passed": rating_passed,
                "detail": f"{candidate['rating']} {'>=' if rating_passed else '<'} {min_rating} threshold"
            },
            "min_reviews": {
                "passed": reviews_passed,
                "detail": f"{candidate['reviews']} {'>=' if reviews_passed else '<'} {min_reviews} minimum"
            },
        }
        
        qualified = price_passed and rating_passed and reviews_passed
        
        evaluation = {
            "asin": candidate["asin"],
            "title": candidate["title"],
            "metrics": {
                "price": candidate["price"],
                "rating": candidate["rating"],
                "reviews": candidate["reviews"],
            },
            "filter_results": filter_results,
            "qualified": qualified,
        }
        
        evaluations.append(evaluation)
        
        if qualified:
            qualified_candidates.append(candidate)
    
    trace.add_step(
        step_name="apply_filters",
        input_data={
            "candidates_count": len(candidates),
            "reference_product": reference_product,
        },
        filters_applied=filters_applied,
        evaluations=evaluations,
        output_data={
            "total_evaluated": len(candidates),
            "passed": len(qualified_candidates),
            "failed": len(candidates) - len(qualified_candidates),
        },
        reasoning=f"Applied price, rating, and review count filters to narrow candidates from {len(candidates)} to {len(qualified_candidates)}"
    )
    
    return qualified_candidates


def rank_and_select(
    candidates: List[Dict[str, Any]],
    reference_product: Dict[str, Any],
    trace
) -> Dict[str, Any]:
    if not candidates:
        trace.add_step(
            step_name="rank_and_select",
            input_data={"candidates_count": 0},
            output_data={"selected_competitor": None},
            reasoning="No qualified candidates available for ranking"
        )
        return None
    
    ranking_criteria = {
        "primary": "review_count",
        "secondary": "rating",
        "tertiary": "price_proximity",
    }
    
    ref_price = reference_product["price"]
    max_reviews = max(c["reviews"] for c in candidates)
    max_rating = max(c["rating"] for c in candidates)
    
    ranked = []
    for candidate in candidates:
        review_score = candidate["reviews"] / max_reviews if max_reviews > 0 else 0
        rating_score = candidate["rating"] / max_rating if max_rating > 0 else 0
        
        price_diff = abs(candidate["price"] - ref_price)
        max_price_diff = max(abs(c["price"] - ref_price) for c in candidates)
        price_proximity_score = 1 - (price_diff / max_price_diff) if max_price_diff > 0 else 1
        
        total_score = (review_score * 0.5) + (rating_score * 0.3) + (price_proximity_score * 0.2)
        
        ranked.append({
            "asin": candidate["asin"],
            "title": candidate["title"],
            "metrics": {
                "price": candidate["price"],
                "rating": candidate["rating"],
                "reviews": candidate["reviews"],
            },
            "score_breakdown": {
                "review_count_score": round(review_score, 2),
                "rating_score": round(rating_score, 2),
                "price_proximity_score": round(price_proximity_score, 2),
            },
            "total_score": round(total_score, 2),
        })
    
    ranked.sort(key=lambda x: x["total_score"], reverse=True)
    
    for i, item in enumerate(ranked):
        item["rank"] = i + 1
    
    selected = ranked[0]
    
    trace.add_step(
        step_name="rank_and_select",
        input_data={
            "candidates_count": len(candidates),
            "reference_product": reference_product,
        },
        ranking_criteria=ranking_criteria,
        ranked_candidates=ranked,
        selection={
            "asin": selected["asin"],
            "title": selected["title"],
            "reason": f"Highest overall score ({selected['total_score']}) - top review count ({selected['metrics']['reviews']}) with strong rating ({selected['metrics']['rating']}★)"
        },
        output_data={
            "selected_competitor": {
                "asin": selected["asin"],
                "title": selected["title"],
                "price": selected["metrics"]["price"],
                "rating": selected["metrics"]["rating"],
                "reviews": selected["metrics"]["reviews"],
            }
        },
        reasoning=f"Ranked {len(candidates)} candidates and selected top match based on review count, rating, and price proximity"
    )
    
    return selected


def find_competitor(reference_product: Dict[str, Any], execution_id: str = None, storage_path: str = None):
    try:
        from django.conf import settings
        storage_path = storage_path or getattr(settings, 'XRAY_STORAGE_PATH', 'xray_data')
    except ImportError:
        if storage_path is None:
            storage_path = str(Path(__file__).parent.parent / 'xray_data')
    
    from xray.core import XRay, XRayContext
    xray = XRay(storage_path=storage_path)
    
    with XRayContext(xray=xray, execution_id=execution_id, metadata={"workflow": "competitor_selection"}) as trace:
        keywords = generate_keywords(
            reference_product["title"],
            reference_product.get("category", "Sports & Outdoors"),
            trace
        )
        
        candidates = search_candidates(keywords, limit=50, trace=trace)
        
        qualified = apply_filters(candidates, reference_product, trace)
        
        selected = rank_and_select(qualified, reference_product, trace)
        
        return {
            "execution_id": trace.execution_id,
            "selected_competitor": selected,
        }


if __name__ == "__main__":
    reference = {
        "asin": "B0XYZ123",
        "title": "Stainless Steel Water Bottle 32oz Insulated",
        "category": "Sports & Outdoors",
        "price": 29.99,
        "rating": 4.2,
        "reviews": 1247,
    }
    
    result = find_competitor(reference)
    print(f"Execution ID: {result['execution_id']}")
    print(f"Selected Competitor: {result['selected_competitor']['title']}")

