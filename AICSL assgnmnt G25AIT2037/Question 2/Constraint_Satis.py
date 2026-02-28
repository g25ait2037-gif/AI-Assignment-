import re
import time
from typing import Dict, List, Set, Tuple, Optional

class CSPSolver:
    def __init__(self, bots: List[str], slots: List[int], 
                 domains: Dict[int, Set[str]], 
                 constraints: Dict[str, List[Tuple[int, int]]],
                 global_constraints: List[str]):
        self.bots = bots
        self.slots = slots
        self.domains = {slot: set(domain) for slot, domain in domains.items()}
        self.initial_domains = {slot: set(domain) for slot, domain in domains.items()}
        self.constraints = constraints
        self.global_constraints = global_constraints
        self.assignment = {}
        self.assignment_count = 0
        self.heuristic = "Minimum Remaining Values (MRV)"
        self.inference = "Forward Checking"
        
    def is_consistent(self, slot: int, bot: str) -> bool:
        """Check if assigning bot to slot is consistent with current assignment"""
        temp_assignment = self.assignment.copy()
        temp_assignment[slot] = bot
        
        if 'NoBackToBack' in self.constraints:
            for slot1, slot2 in self.constraints['NoBackToBack']:
                if slot1 in temp_assignment and slot2 in temp_assignment:
                    if temp_assignment[slot1] == temp_assignment[slot2]:
                        return False
        
        return True
    
    def forward_checking(self, slot: int, bot: str) -> Dict[int, Set[str]]:
        """Apply forward checking after assignment"""
        updated_domains = {}
        
        if 'NoBackToBack' in self.constraints:
            for slot1, slot2 in self.constraints['NoBackToBack']:
                if slot == slot1 and slot2 not in self.assignment:
                    if slot2 in self.domains and bot in self.domains[slot2]:
                        if slot2 not in updated_domains:
                            updated_domains[slot2] = self.domains[slot2].copy()
                        updated_domains[slot2].discard(bot)
                
                elif slot == slot2 and slot1 not in self.assignment:
                    if slot1 in self.domains and bot in self.domains[slot1]:
                        if slot1 not in updated_domains:
                            updated_domains[slot1] = self.domains[slot1].copy()
                        updated_domains[slot1].discard(bot)
        
        return updated_domains
    
    def select_unassigned_variable(self) -> Optional[int]:
        """Select variable using MRV heuristic"""
        unassigned = [slot for slot in self.slots if slot not in self.assignment]
        if not unassigned:
            return None
        
        return min(unassigned, key=lambda s: len(self.domains[s]))
    
    def check_global_constraints(self) -> bool:
        """Check if global constraints are satisfied"""
        if 'MinimumCoverage' in self.global_constraints:
            assigned_bots = set(self.assignment.values())
            return len(assigned_bots) == len(self.bots)
        return True
    
    def backtrack(self) -> bool:
        """Backtracking search algorithm"""
        if len(self.assignment) == len(self.slots):
            return self.check_global_constraints()
        
        slot = self.select_unassigned_variable()
        if slot is None:
            return False
        
        for bot in list(self.domains[slot]):
            self.assignment_count += 1
            
            if self.is_consistent(slot, bot):
                self.assignment[slot] = bot
                
                updated_domains = self.forward_checking(slot, bot)
                
                domain_valid = all(len(domain) > 0 for s, domain in updated_domains.items())
                
                if domain_valid:
                    saved_domains = {s: self.domains[s].copy() for s in self.domains}
                    
                    for s, domain in updated_domains.items():
                        self.domains[s] = domain
                    
                    if self.backtrack():
                        return True
                    
                    self.domains = saved_domains
                
                del self.assignment[slot]
        
        return False
    
    def solve(self) -> Tuple[bool, float, Dict[int, str]]:
        """Solve the CSP"""
        start_time = time.time()
        success = self.backtrack()
        end_time = time.time()
        
        return success, end_time - start_time, self.assignment.copy()


def read_input(filename: str) -> Tuple[List[str], List[int], Dict[int, Set[str]], 
                                       Dict[str, List[Tuple[int, int]]], List[str]]:
    """Read input from file"""
    with open(filename, 'r') as f:
        lines = [line.strip() for line in f if line.strip()]
    
    bots = []
    slots = []
    domains = {}
    constraints = {}
    global_constraints = []
    
    current_section = None
    
    for line in lines:
        if line.startswith('BOTS:'):
            bots = [b.strip() for b in line.split(':')[1].split(',')]
        elif line.startswith('SLOTS:'):
            slots = [int(s.strip()) for s in line.split(':')[1].split(',')]
            for slot in slots:
                domains[slot] = set(bots)
        elif line.startswith('UNARY_CONSTRAINTS:'):
            current_section = 'UNARY'
        elif line.startswith('BINARY_CONSTRAINTS:'):
            current_section = 'BINARY'
        elif line.startswith('GLOBAL_CONSTRAINTS:'):
            current_section = 'GLOBAL'
        elif current_section == 'UNARY':
            parts = line.split(':')
            slot = int(parts[0].replace('Slot', '').strip())
            allowed_bots = [b.strip() for b in parts[1].split(',')]
            domains[slot] = set(allowed_bots)
        elif current_section == 'BINARY':
            parts = line.split(':')
            constraint_name = parts[0].strip()
            pairs_str = parts[1].strip()
            pairs = [(int(s1), int(s2))
                     for s1, s2 in re.findall(r'\((\d+)\s*,\s*(\d+)\)', pairs_str)]
            constraints[constraint_name] = pairs
        elif current_section == 'GLOBAL':
            parts = line.split(':')
            global_constraints.append(parts[0].strip())
    
    return bots, slots, domains, constraints, global_constraints


def write_output(filename: str, success: bool, heuristic: str, inference: str,
                constraints_desc: str, assignment: Dict[int, str], 
                assignment_count: int, time_taken: float):
    """Write output to file"""
    with open(filename, 'w') as f:
        f.write("=" * 60 + "\n")
        f.write("CSP SOLVER OUTPUT\n")
        f.write("=" * 60 + "\n\n")
        
        f.write(f"Status: {'SUCCESS' if success else 'FAILURE'}\n\n")
        
        f.write(f"Heuristic Used: {heuristic}\n")
        f.write(f"Inference Method: {inference}\n\n")
        
        f.write("Constraints Applied:\n")
        f.write(f"{constraints_desc}\n\n")
        
        if success:
            f.write("Final Assignment:\n")
            for slot in sorted(assignment.keys()):
                f.write(f"  Slot {slot}: Bot {assignment[slot]}\n")
        else:
            f.write("No valid assignment found.\n")
        
        f.write(f"\nTotal Assignments Tried: {assignment_count}\n")
        f.write(f"Time Taken: {time_taken:.6f} seconds\n\n")
        
        f.write("Performance Analysis:\n")
        if time_taken < 0.001:
            f.write("  Excellent - Solved in under 1ms\n")
        elif time_taken < 0.01:
            f.write("  Very Good - Solved in under 10ms\n")
        elif time_taken < 0.1:
            f.write("  Good - Solved in under 100ms\n")
        else:
            f.write(f"  Acceptable - Solved in {time_taken*1000:.2f}ms\n")
        
        f.write(f"  Search Efficiency: {assignment_count} assignments explored\n")
        f.write("=" * 60 + "\n")


def main():
    bots, slots, domains, constraints, global_constraints = read_input('Input.txt')
    
    solver = CSPSolver(bots, slots, domains, constraints, global_constraints)
    
    success, time_taken, assignment = solver.solve()
    
    constraints_desc = "1. No Back-to-Back: A bot cannot work two consecutive slots\n"
    constraints_desc += "2. Maintenance Break: Bot C cannot work in Slot 4\n"
    constraints_desc += "3. Minimum Coverage: Every bot must be used at least once"
    
    write_output('output.txt', success, solver.heuristic, solver.inference,
                constraints_desc, assignment, solver.assignment_count, time_taken)
    
    print("=" * 60)
    print("CSP SOLVER - Digital Library Security Bot Scheduling")
    print("=" * 60)
    print(f"\nStatus: {'SUCCESS' if success else 'FAILURE'}\n")
    
    if success:
        print("Final Assignment:")
        for slot in sorted(assignment.keys()):
            print(f"  Slot {slot}: Bot {assignment[slot]}")
    else:
        print("No valid assignment found.")
    
    print(f"\nTotal Assignments Tried: {solver.assignment_count}")
    print(f"Time Taken: {time_taken:.6f} seconds")
    print(f"\nResults saved to output.txt")
    print("=" * 60)


if __name__ == "__main__":
    main()