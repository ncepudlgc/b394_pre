MAX_FLOAT_ERROR = .000001


class Distribution:    
    def __init__(self, dist_dict):
        self.distribution = dict()
        if sum(dist_dict.values()) > 1 + MAX_FLOAT_ERROR: raise ValueError()
        
        for key,value in dist_dict.items():
            self.distribution[key] = value
        self.distribution.setdefault(0, 0.0)
        self.distribution[0] += 1 - sum(dist_dict.values())
    
    def items(self):
        return self.distribution.items()



def get_chance_of_getting_resources(distribution, distribution_instances, resource_min):
    # requires 0 resources -> 100% chance of attaining
    if resource_min <= 0:
        return 1.0

    # 0 instances of the distribution -> 0% chance of attaining
    if distribution_instances <= 0:
        return 0.0

    total_success_chance = 0.0
    for resource_amount, chance_to_attain in distribution.items():
        # find chance of success with the amount of resources
        chance = get_chance_of_getting_resources(distribution,
                                                 distribution_instances - 1, \
                                                 resource_min - resource_amount)

        # the contribution of this iteration is equal to
        #   the chance this iteration is successful times
        #   the chance this iteration occurrs
        total_success_chance += chance * chance_to_attain

    return total_success_chance


if __name__ == "__main__":
    coin_dist = Distribution({1: .5, 0: .5})
    d6_dist = Distribution({1: 1/6, 2: 1/6, 3: 1/6, 4: 1/6, 5: 1/6, 6: 1/6})
    
    chance = get_chance_of_getting_resources(d6_dist, 2, 11)
    print(f"Chance: {chance*100}%")
    
