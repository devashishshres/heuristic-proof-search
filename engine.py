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


# Returns True if all conditions are already known
def can_apply(rules, facts):
    # Conditions not defined in facts
    for cond in rules["conditions"]:
        if cond not in facts:
            return False

    return True


# Returns number of unknown conditions in a rule
def heuristic_score(rules, facts):
    count = 0  # Keep track of number of unknown conditions

    # Check number of unknown conditions in current rule and update count accordingly
    for cond in rules["conditions"]:
        if cond not in facts:
            count += 1

    return count


# Automatically discovers new facts by applying available rules until either
# a goal is reached OR no additional facts can be discovered
def forward_chaining(rules, facts, goal):
    known_facts = facts.copy()  # Copy facts so original isn't affected
    rules_checked = 0      # no. of rules checked, including repeated checks
    rules_applied = []      # use of rule IDs that produced new facts

    if goal in known_facts:
        return (True, 0, [])

    made_progress = True    # Check that keeps track if any progress is made in the iteration

    while made_progress:
        made_progress = False

        for rule in rules:
            rules_checked += 1 # Increment no. of rules checked

            # Two conditions must be satisfied before adding a new fact
            if rule["conclusion"] not in known_facts and can_apply(rule, known_facts):    
                known_facts.add(rule["conclusion"])
                rules_applied.append(rule["id"])    # Add applied rule to list
                made_progress = True

            if goal in known_facts:
                return (True, rules_checked, rules_applied)
        
    return (False, rules_checked, rules_applied)
