from numpy import sqrt, array, sum
try:
    from numpy import pow # type: ignore
except ImportError:
    from numpy import power as pow

from typing import Dict, List

def fetch_restaurant_data(restaurant_name: str) -> Dict[str, List[str]]:
    reviews_line = None
    
    result = {restaurant_name: []}

    with open('restaurantes.txt', 'r') as file:
        for line in file.read().splitlines():
            if line.startswith(restaurant_name):
                reviews_line = line
                break

    if not reviews_line is None:
        _, reviews = reviews_line.split('. ', 1)
        result[restaurant_name] = list(review.strip('.') for review in reviews.split('. '))

    return result

def calculate_overall_score(restaurant_name: str, food_scores: List[int], customer_service_scores: List[int]) -> Dict[str, float]:
    if not food_scores or not customer_service_scores:
        return {restaurant_name: 0.0}

    N_food_scores = len(food_scores)
    N_customer_service_scores = len(customer_service_scores)
    
    if N_food_scores == 0 and N_customer_service_scores == 0:
        return {restaurant_name: 0.0}
    
    if N_food_scores != N_customer_service_scores:
        # TODO: Representaria um erro
        return {restaurant_name: 0.0}
    
    food_arr = array(food_scores, dtype=float)
    customer_service_arr = array(customer_service_scores, dtype=float)

    overall_score = sum(sqrt(pow(food_arr, 2) * customer_service_arr)) / (N_food_scores * sqrt(125)) * 10

    return {restaurant_name: float('{0:.3f}'.format(overall_score))}
    