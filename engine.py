# This python file applies rules and derives conclusions


# Known conditions
facts = {"A", "B", "C", "D"}

rules = [
    {"id": "R1", "conditions": {"X", "Y"}, "conclusion": "G"},
    {"id": "R2", "conditions": {"A", "B", "C"}, "conclusion": "G"},
    {"id": "R3", "conditions": {"A", "Z"}, "conclusion": "G"},
    {"id": "R4", "conditions": {"B", "C"}, "conclusion": "X"},
    {"id": "R5", "conditions": {"A", "D"}, "conclusion": "Y"},
    {"id": "R6", "conditions": {"C"}, "conclusion": "Z"},
]

probabilities = {
    "A": 0.90,
    "B": 0.85,
    "C": 0.80,
    "D": 0.75,
    "X": 0.95,
    "Y": 0.95,
    "Z": 0.70
}


# Returns True if all conditions are already known
def can_apply(rule, facts):
    # Conditions not defined in facts
    for cond in rule["conditions"]:
        if cond not in facts:
            return False

    return True


# Returns number of unknown conditions in a rule
def heuristic_score(rule, facts):
    count = 0  # Keep track of number of unknown conditions

    # Check number of unknown conditions in current rule and update count accordingly
    for cond in rule["conditions"]:
        if cond not in facts:
            count += 1

    return count


# Returns probability score of conditions of a rule
def probability_score(rule, probabilities):
    product = 1

    for cond in rule["conditions"]:
        product *= probabilities[cond]

    return product


# Forward Chaining Implementation - Automatically discovers new facts by applying available rules until either
# a goal is reached OR no additional facts can be discovered
def forward_chaining(rules, facts, goal):
    known_facts = facts.copy()  # Copy facts so original isn't affected
    rules_checked = 0  # no. of rules checked, including repeated checks
    rules_applied = []  # use of rule IDs that produced new facts

    if goal in known_facts:
        return (True, 0, [])

    made_progress = (
        True  # Check that keeps track if any progress is made in the iteration
    )

    while made_progress:
        made_progress = False

        for rule in rules:
            rules_checked += 1  # Increment no. of rules checked

            # Two conditions must be satisfied before adding a new fact
            if rule["conclusion"] not in known_facts and can_apply(rule, known_facts):
                known_facts.add(rule["conclusion"])
                rules_applied.append(rule["id"])  # Add applied rule to list
                made_progress = True

            if goal in known_facts:
                return (True, rules_checked, rules_applied)

    return (False, rules_checked, rules_applied)


# Backward Chaining Implementation - Start from the goal and recursively move until only the already existing facts are left
def backward_chaining(rules, facts, goal, strategy='basic', probabilities=None):
    # Handle invalid inputs
    if strategy not in {"basic", "unknown", "probability"}:
        raise ValueError("Invalid search strategy")
    if strategy == "probability" and probabilities is None:
        raise ValueError("Probability strategy requires probabilities")

    known_facts = facts.copy()
    visiting = set()  # Stores facts currently trying to establish

    # For performance measurements
    rules_checked = 0  # Keeps track of every rule examined while finding matching rules
    rules_attempted = 0  # Keeps track of matching rules we are trying to establish
    rules_applied = []  # IDs of rules that successfuly established new facts

    # Determine if goal can be reached with existing facts and rules
    def prove(current_goal):
        nonlocal rules_checked, rules_attempted

        # Base case - If goal is already known
        if current_goal in known_facts:
            return True

        # If current goal is already being investigated, abandon this branch
        if current_goal in visiting:
            return False

        visiting.add(current_goal)  # Add current goal to facts we are currently trying to establish

        # Find rules that produce current goal
        matching_rules = []
        for rule in rules:
            rules_checked += 1
            if rule["conclusion"] == current_goal:
                matching_rules.append(rule)

        # Prioritize fewest unknown conditions
        if strategy == "unknown":
            matching_rules.sort(key=lambda rule: heuristic_score(rule, known_facts))

        # Prioritize highest probability
        elif strategy == "probability":
            matching_rules.sort(key=lambda rule: probability_score(rule, probabilities), reverse=True)


        for rule in matching_rules:
            rules_attempted += 1
            all_conditions_met = True  # Assume all conditions can be proven

            # Recursively prove each condition
            for condition in sorted(rule["conditions"]):
                if not prove(condition):
                    all_conditions_met = False
                    break

            if all_conditions_met:
                rules_applied.append(rule["id"])
                known_facts.add(current_goal)
                visiting.remove(current_goal)
                return True

        # All possible rules failed
        visiting.remove(current_goal)

        return False

    result = prove(goal)
    return result, rules_checked, rules_attempted, rules_applied


if __name__ == "__main__":
    for strategy in ["basic", "unknown", "probability"]:
        result = backward_chaining(
            rules, facts, "G",
            strategy=strategy,
            probabilities=probabilities
        )

        print(strategy, result)
