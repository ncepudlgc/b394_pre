MAX_FLOAT_ERROR = .000001


class Distribution:    
    def __init__(self, dist_dict):
        # Type checking for dist_dict
        if not isinstance(dist_dict, dict):
            print(f"Error: dist_dict must be a dictionary, got {type(dist_dict).__name__}")
            raise TypeError(f"dist_dict must be a dictionary, got {type(dist_dict).__name__}")
        
        if len(dist_dict) == 0:
            print("Error: dist_dict cannot be empty")
            raise ValueError("dist_dict cannot be empty")
        
        # Check that all keys are numeric
        for key in dist_dict.keys():
            if not isinstance(key, (int, float)):
                print(f"Error: All keys must be numeric (int or float), got {type(key).__name__} for key {key}")
                raise TypeError(f"All keys must be numeric (int or float), got {type(key).__name__} for key {key}")
        
        # Check that all values are numeric and non-negative
        for key, value in dist_dict.items():
            if not isinstance(value, (int, float)):
                print(f"Error: All values must be numeric (int or float), got {type(value).__name__} for key {key}")
                raise TypeError(f"All values must be numeric (int or float), got {type(value).__name__} for key {key}")
            if value < 0:
                print(f"Error: All values must be non-negative, got {value} for key {key}")
                raise ValueError(f"All values must be non-negative, got {value} for key {key}")
        
        # Check that sum of probabilities is valid
        total_prob = sum(dist_dict.values())
        if total_prob > 1 + MAX_FLOAT_ERROR:
            print(f"Error: Sum of probabilities ({total_prob}) exceeds 1.0")
            raise ValueError(f"Sum of probabilities ({total_prob}) exceeds 1.0")
        if total_prob < 0:
            print(f"Error: Sum of probabilities ({total_prob}) cannot be negative")
            raise ValueError(f"Sum of probabilities ({total_prob}) cannot be negative")
        
        self.distribution = dict()
        for key, value in dist_dict.items():
            self.distribution[key] = float(value)
        self.distribution.setdefault(0, 0.0)
        self.distribution[0] += 1 - total_prob
    
    def items(self):
        return self.distribution.items()
    
    def __add__(self, other):
        """Add two distributions. Returns a new distribution representing the sum of resources."""
        if not isinstance(other, Distribution):
            print(f"Error: Can only add Distribution to Distribution, got {type(other).__name__}")
            raise TypeError(f"Can only add Distribution to Distribution, got {type(other).__name__}")
        
        result = {}
        for key1, prob1 in self.items():
            for key2, prob2 in other.items():
                new_key = key1 + key2
                result[new_key] = result.get(new_key, 0.0) + prob1 * prob2
        
        return Distribution(result)
    
    def __sub__(self, other):
        """Subtract two distributions. Returns a new distribution representing the difference of resources."""
        if not isinstance(other, Distribution):
            print(f"Error: Can only subtract Distribution from Distribution, got {type(other).__name__}")
            raise TypeError(f"Can only subtract Distribution from Distribution, got {type(other).__name__}")
        
        result = {}
        for key1, prob1 in self.items():
            for key2, prob2 in other.items():
                new_key = key1 - key2
                result[new_key] = result.get(new_key, 0.0) + prob1 * prob2
        
        return Distribution(result)
    
    def __mul__(self, other):
        """Multiply distribution by an integer. Returns a new distribution representing n instances added together."""
        if not isinstance(other, int):
            print(f"Error: Can only multiply Distribution by integer, got {type(other).__name__}")
            raise TypeError(f"Can only multiply Distribution by integer, got {type(other).__name__}")
        
        if other < 0:
            print(f"Error: Cannot multiply Distribution by negative integer, got {other}")
            raise ValueError(f"Cannot multiply Distribution by negative integer, got {other}")
        
        if other == 0:
            # Zero instances means we always get 0 resources
            return Distribution({0: 1.0})
        
        if other == 1:
            # One instance is just the distribution itself
            return Distribution(self.distribution)
        
        # For other > 1, add the distribution to itself (other-1) more times
        result = Distribution(self.distribution)
        for _ in range(other - 1):
            result = result + Distribution(self.distribution)
        
        return result
    
    def __rmul__(self, other):
        """Allow integer * Distribution syntax."""
        return self.__mul__(other)



def get_chance_of_getting_resources(distribution, distribution_instances, resource_min):
    # Type checking for distribution
    if not isinstance(distribution, Distribution):
        print(f"Error: distribution must be a Distribution instance, got {type(distribution).__name__}")
        raise TypeError(f"distribution must be a Distribution instance, got {type(distribution).__name__}")
    
    # Type checking for distribution_instances
    if not isinstance(distribution_instances, int):
        print(f"Error: distribution_instances must be an integer, got {type(distribution_instances).__name__}")
        raise TypeError(f"distribution_instances must be an integer, got {type(distribution_instances).__name__}")
    
    if distribution_instances < 0:
        print(f"Error: distribution_instances must be non-negative, got {distribution_instances}")
        raise ValueError(f"distribution_instances must be non-negative, got {distribution_instances}")
    
    # Type checking for resource_min
    if not isinstance(resource_min, (int, float)):
        print(f"Error: resource_min must be numeric (int or float), got {type(resource_min).__name__}")
        raise TypeError(f"resource_min must be numeric (int or float), got {type(resource_min).__name__}")
    
    # requires 0 resources -> 100% chance of attaining
    if resource_min <= 0:
        return 1.0

    # 0 instances of the distribution -> 0% chance of attaining
    if distribution_instances == 0:
        return 0.0

    total_success_chance = 0.0
    for resource_amount, chance_to_attain in distribution.items():
        # find chance of success with the amount of resources
        chance = get_chance_of_getting_resources(distribution,
                                                 distribution_instances - 1,
                                                 resource_min - resource_amount)

        # the contribution of this iteration is equal to
        #   the chance this iteration is successful times
        #   the chance this iteration occurrs
        total_success_chance += chance * chance_to_attain

    return total_success_chance


if __name__ == "__main__":
    # Test basic functionality
    coin_dist = Distribution({1: .5, 0: .5})
    d6_dist = Distribution({1: 1/6, 2: 1/6, 3: 1/6, 4: 1/6, 5: 1/6, 6: 1/6})
    
    chance = get_chance_of_getting_resources(d6_dist, 2, 11)
    print(f"Chance of getting at least 11 from 2 d6: {chance*100}%")
    
    # Test coin flip example from README
    coin_chance = get_chance_of_getting_resources(coin_dist, 2, 1)
    print(f"Chance of getting at least 1 head from 2 coin flips: {coin_chance*100}%")
    
    # Test addition: coin + d6
    combined = coin_dist + d6_dist
    print(f"\nCoin + d6 distribution:")
    for key, prob in sorted(combined.items()):
        if prob > 0:
            print(f"  {key}: {prob:.6f}")
    
    # Test subtraction: d6 - coin
    diff = d6_dist - coin_dist
    print(f"\nd6 - coin distribution:")
    for key, prob in sorted(diff.items()):
        if prob > 0:
            print(f"  {key}: {prob:.6f}")
    # Check the example: value 0 should have probability 1/12
    print(f"  Probability of 0: {diff.distribution.get(0, 0):.6f} (expected: {1/12:.6f})")
    
    # Test multiplication: 2 * coin (should be same as coin + coin)
    two_coins = 2 * coin_dist
    print(f"\n2 * coin distribution:")
    for key, prob in sorted(two_coins.items()):
        if prob > 0:
            print(f"  {key}: {prob:.6f}")
    
