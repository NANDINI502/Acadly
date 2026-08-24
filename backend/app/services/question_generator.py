import logging
import random
import json
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.assignment import Assignment
from app.models.student import Student
from app.models.question import Question, DifficultyLevel
from app.database import AsyncSessionLocal

logger = logging.getLogger(__name__)

# Fallback curated questions grounded in Introduction to Algorithms (CLRS)
TOPIC_FALLBACKS = {
    "dynamic programming": {
        "easy": {
            "question_text": "Explain the two key characteristics required for a problem to be solved using Dynamic Programming: Optimal Substructure and Overlapping Subproblems. Illustrate with the Fibonacci sequence or 0/1 Knapsack problem.",
            "rubric_internal": "3 marks: Clear definition and explanation of Optimal Substructure. 3 marks: Clear explanation of Overlapping Subproblems with recursion tree vs memoization/tabulation. 4 marks: Accurate illustrative example with recurrence relation.",
            "ideal_answer": "1. Optimal Substructure: An optimal solution to the problem contains optimal solutions to its subproblems.\n2. Overlapping Subproblems: A recursive algorithm revisits the same subproblems repeatedly rather than generating new subproblems.\nExample: In computing Fibonacci numbers, F(n) = F(n-1) + F(n-2), F(n-2) is solved multiple times in recursion. Dynamic programming avoids this by storing results in a table, reducing time complexity from O(2^n) to O(n).",
            "citation": "Introduction to Algorithms (CLRS 3rd Ed.) - Chapter 15: Dynamic Programming, Section 15.3 'Elements of dynamic programming'."
        },
        "medium": {
            "question_text": "Describe the Dynamic Programming formulation for the Longest Common Subsequence (LCS) problem for two sequences X = <x1, ..., xm> and Y = <y1, ..., yn>. Write the recursive formula for c[i, j] and state the time and space complexity.",
            "rubric_internal": "4 marks: Correct definition of subproblems and base cases. 4 marks: Complete recurrence relation for c[i,j] when x_i == y_j and x_i != y_j. 2 marks: Accurate O(m*n) time and space complexity analysis.",
            "ideal_answer": "Let c[i, j] be the length of an LCS of prefixes X_i and Y_j.\nRecurrence:\n- c[i, j] = 0 if i=0 or j=0\n- c[i, j] = c[i-1, j-1] + 1 if i,j > 0 and x_i = y_j\n- c[i, j] = max(c[i-1, j], c[i, j-1]) if i,j > 0 and x_i != y_j\nTime Complexity: O(m * n) since each table entry takes O(1) to compute. Space Complexity: O(m * n) for the DP table.",
            "citation": "Introduction to Algorithms (CLRS 3rd Ed.) - Chapter 15: Dynamic Programming, Section 15.4 'Longest common subsequence'."
        },
        "hard": {
            "question_text": "Formulate the Matrix-Chain Multiplication problem. Given dimensions p = <p0, p1, ..., pn>, write the dynamic programming recurrence for m[i, j] (minimum number of scalar multiplications). Explain how the optimal parenthesization is reconstructed.",
            "rubric_internal": "4 marks: Clear definition of the objective and recurrence formula for m[i,j]. 3 marks: Explanation of the split index k and minimization over i <= k < j. 3 marks: Explanation of the auxiliary s[i,j] table used to reconstruct parentheses.",
            "ideal_answer": "Recurrence:\n- m[i, j] = 0 if i = j\n- m[i, j] = min_{i <= k < j} { m[i, k] + m[k+1, j] + p_{i-1} * p_k * p_j } if i < j\nReconstruction: Maintain a table s[i, j] storing the value of k at which the optimal split occurred. Use a recursive procedure PRINT-OPTIMAL-PARENS(s, i, j) to output the parenthesization.",
            "citation": "Introduction to Algorithms (CLRS 3rd Ed.) - Chapter 15: Dynamic Programming, Section 15.2 'Matrix-chain multiplication'."
        }
    },
    "greedy algorithms": {
        "easy": {
            "question_text": "Explain the Greedy-Choice Property and how it distinguishes greedy algorithms from dynamic programming. Give an example of an Activity-Selection problem.",
            "rubric_internal": "4 marks: Definition of greedy-choice property. 3 marks: Comparison with dynamic programming (top-down vs bottom-up/subproblems). 3 marks: Activity selection problem example with sorting by finish time.",
            "ideal_answer": "Greedy-Choice Property: A globally optimal solution can be arrived at by making locally optimal (greedy) choices. Unlike DP, which evaluates all subproblem solutions, greedy algorithms make one choice that looks best at the moment without looking back.\nIn Activity Selection: Sort activities by finish time f_i. Greedily choose the earliest finishing compatible activity.",
            "citation": "Introduction to Algorithms (CLRS 3rd Ed.) - Chapter 16: Greedy Algorithms, Section 16.1 'An activity-selection problem'."
        },
        "medium": {
            "question_text": "Explain Huffman Coding algorithm for data compression. How does the greedy strategy build the optimal prefix tree, and what is its running time?",
            "rubric_internal": "4 marks: Explanation of character frequency min-heap tree building. 3 marks: Prefix-code property and binary tree structure. 3 marks: Correct O(n log n) running time analysis.",
            "ideal_answer": "Huffman coding builds a full binary tree bottom-up. It uses a min-priority queue keyed by frequency. In each step, extract the two nodes x and y with lowest frequencies, create a new internal node z with frequency freq(x) + freq(y), and reinsert z. Repeat until one tree remains.\nRunning Time: O(n log n) for n characters using a binary min-heap.",
            "citation": "Introduction to Algorithms (CLRS 3rd Ed.) - Chapter 16: Greedy Algorithms, Section 16.3 'Huffman codes'."
        },
        "hard": {
            "question_text": "Compare the 0/1 Knapsack Problem and Fractional Knapsack Problem. Prove why the greedy strategy works for the Fractional Knapsack Problem but fails for the 0/1 Knapsack Problem.",
            "rubric_internal": "4 marks: Clear distinction between integer 0/1 choice and divisible fractional choice. 3 marks: Demonstration of greedy sorting by value/weight ratio. 3 marks: Counterexample showing greedy fails on 0/1 knapsack.",
            "ideal_answer": "In Fractional Knapsack, items can be divided; sorting by value-to-weight ratio (v_i/w_i) and greedily taking highest density items yields optimal total value by the greedy-choice property.\nIn 0/1 Knapsack, taking the highest density item may leave empty space that cannot be filled, leading to suboptimal total value (e.g. Capacity 50; Item 1: w=10, v=60; Item 2: w=20, v=100; Item 3: w=30, v=120. Greedy takes Item 1 + Item 2 = 160, but Item 2 + Item 3 = 220).",
            "citation": "Introduction to Algorithms (CLRS 3rd Ed.) - Chapter 16: Greedy Algorithms, Section 16.2 'Elements of the greedy strategy'."
        }
    },
    "graph algorithms": {
        "easy": {
            "question_text": "Compare Breadth-First Search (BFS) and Depth-First Search (DFS) in terms of traversal strategy, data structures used, and standard time/space complexity.",
            "rubric_internal": "3 marks: Traversal strategy (level-order vs deep paths). 3 marks: Data structures (Queue for BFS, Stack/Recursion for DFS). 4 marks: Time complexity O(V + E) and space complexity O(V).",
            "ideal_answer": "BFS visits vertices layer by layer using a FIFO Queue, finding shortest paths in unweighted graphs. DFS explores as deeply as possible along each branch using a LIFO Stack or recursion, producing discovery/finish times and DFS trees.\nBoth run in O(V + E) time on adjacency lists and require O(V) memory for visited states and queue/stack.",
            "citation": "Introduction to Algorithms (CLRS 3rd Ed.) - Chapter 22: Elementary Graph Algorithms, Sections 22.2 & 22.3."
        },
        "medium": {
            "question_text": "Explain Dijkstra's Algorithm for Single-Source Shortest Paths on a directed graph with non-negative edge weights. Why does it fail when negative weight edges exist?",
            "rubric_internal": "4 marks: Algorithm steps (relaxation, priority queue). 3 marks: Non-negative weight requirement and why negative cycles/edges violate greedy property. 3 marks: Time complexity analysis with min-heap O((V + E) log V).",
            "ideal_answer": "Dijkstra maintains a set S of vertices whose final shortest-path weights have been determined. At each step, select u with minimum d[u], add to S, and relax all outgoing edges (u, v). If negative weights exist, a vertex already in S might have a shorter path discovered later, violating the assumption that d[u] is final when extracted.\nTime Complexity: O((V + E) log V) with a binary min-heap.",
            "citation": "Introduction to Algorithms (CLRS 3rd Ed.) - Chapter 24: Single-Source Shortest Paths, Section 24.3 'Dijkstra's algorithm'."
        },
        "hard": {
            "question_text": "Compare Prim's Algorithm and Kruskal's Algorithm for finding Minimum Spanning Trees (MST). Explain how Kruskal's algorithm uses the Disjoint Set (Union-Find) data structure to prevent cycles.",
            "rubric_internal": "4 marks: Prim's vertex-growing vs Kruskal's edge-sorting approach. 4 marks: Disjoint-set operations (Find-Set, Union) and cycle detection in Kruskal's algorithm. 2 marks: O(E log V) running time.",
            "ideal_answer": "Prim's grows a single tree from a root vertex, greedily adding the lightest edge connecting the tree to a non-tree vertex using a min-priority queue.\nKruskal's sorts all edges by weight in ascending order and considers them one by one. It maintains a Disjoint Set data structure where each vertex starts in its own set. For edge (u, v), if FIND-SET(u) != FIND-SET(v), adding the edge will not create a cycle, so the edge is added to the MST and UNION(u, v) is performed.\nRunning Time: O(E log V).",
            "citation": "Introduction to Algorithms (CLRS 3rd Ed.) - Chapter 23: Minimum Spanning Trees, Sections 23.2 'Kruskal and Prim'."
        }
    },
    "divide and conquer": {
        "easy": {
            "question_text": "Explain the three steps of the Divide-and-Conquer paradigm: Divide, Conquer, and Combine. Illustrate with Merge Sort.",
            "rubric_internal": "3 marks: Definition of Divide, Conquer, Combine. 4 marks: Merge sort application showing splitting array and merging sorted halves. 3 marks: Recurrence T(n) = 2T(n/2) + O(n) solving to O(n log n).",
            "ideal_answer": "1. Divide the problem into a number of subproblems that are smaller instances of the same problem.\n2. Conquer the subproblems by solving them recursively. If the subproblem sizes are small enough, just solve them in a straightforward manner.\n3. Combine the solutions to the subproblems into the solution for the original problem.\nIn Merge Sort: Divide by finding middle element; Conquer by recursively sorting halves; Combine by MERGE procedure in O(n) time. Total time T(n) = 2T(n/2) + O(n) = O(n log n).",
            "citation": "Introduction to Algorithms (CLRS 3rd Ed.) - Chapter 2: Getting Started, Section 2.3 'Designing algorithms' & Chapter 4: Divide-and-Conquer."
        },
        "medium": {
            "question_text": "State the Master Theorem for solving divide-and-conquer recurrences of the form T(n) = aT(n/b) + f(n). Explain the 3 cases with an example for each.",
            "rubric_internal": "4 marks: Formal statement of Master Theorem conditions (a >= 1, b > 1). 4 marks: Correct explanation of Case 1, Case 2, Case 3 comparing f(n) with n^(log_b a). 2 marks: Valid examples.",
            "ideal_answer": "Master Theorem applies to T(n) = aT(n/b) + f(n) where a >= 1, b > 1.\nCase 1: If f(n) = O(n^{log_b a - epsilon}) for epsilon > 0, then T(n) = Theta(n^{log_b a}). Example: T(n) = 9T(n/3) + n -> Theta(n^2).\nCase 2: If f(n) = Theta(n^{log_b a}), then T(n) = Theta(n^{log_b a} * log n). Example: T(n) = 2T(n/2) + Theta(n) -> Theta(n log n).\nCase 3: If f(n) = Omega(n^{log_b a + epsilon}) for epsilon > 0 and regularity condition af(n/b) <= cf(n) holds, then T(n) = Theta(f(n)). Example: T(n) = 3T(n/4) + n log n -> Theta(n log n).",
            "citation": "Introduction to Algorithms (CLRS 3rd Ed.) - Chapter 4: Divide-and-Conquer, Section 4.5 'The master method for solving recurrences'."
        },
        "hard": {
            "question_text": "Explain Strassen's Algorithm for Matrix Multiplication. How does reducing the number of recursive multiplications from 8 to 7 improve the asymptotic complexity over the standard O(n^3) algorithm?",
            "rubric_internal": "4 marks: Matrix partitioning into 4 submatrices and computing 7 products P1..P7. 3 marks: Recurrence relation T(n) = 7T(n/2) + O(n^2). 3 marks: Master Theorem solution T(n) = O(n^(log_2 7)) approx O(n^2.81).",
            "ideal_answer": "Standard divide-and-conquer matrix multiplication uses 8 recursive multiplications of size (n/2) x (n/2), giving T(n) = 8T(n/2) + O(n^2) = O(n^3).\nStrassen devised 7 strategic products P1, ..., P7 that each require only 1 recursive multiplication and several matrix additions/subtractions.\nThe resulting recurrence is T(n) = 7T(n/2) + O(n^2). By Master Theorem Case 1, log_2 7 approx 2.807, so T(n) = Theta(n^{log_2 7}) = O(n^{2.81}), which strictly improves upon O(n^3).",
            "citation": "Introduction to Algorithms (CLRS 3rd Ed.) - Chapter 4: Divide-and-Conquer, Section 4.2 'Strassen's algorithm for matrix multiplication'."
        }
    }
}

def get_fallback_question(topic: str, difficulty: str, marks: int) -> dict:
    norm_topic = topic.strip().lower()
    matched_topic = None
    for key in TOPIC_FALLBACKS:
        if key in norm_topic or norm_topic in key:
            matched_topic = key
            break
    if not matched_topic:
        matched_topic = "dynamic programming"

    diff = difficulty.lower()
    if diff not in ["easy", "medium", "hard"]:
        diff = "medium"

    data = TOPIC_FALLBACKS[matched_topic][diff]
    return {
        "question_text": data["question_text"],
        "rubric": data["rubric_internal"],
        "ideal_answer": data["ideal_answer"],
        "source_chunks": [
            {
                "citation": data["citation"],
                "text": f"Grounded in syllabus reference: {data['citation']}. Key concepts: {data['ideal_answer'][:200]}..."
            }
        ]
    }

from typing import Optional
from app.database import AsyncSessionLocal

async def generate_questions_for_student(assignment: Assignment, student: Student, db: Optional[AsyncSession] = None):
    logger.info(f"Generating AI questions for {student.name} ({student.email}) on assignment {assignment.id}...")
    try:
        from ai.pipeline import get_pipeline
        pipeline = get_pipeline()
    except Exception as e:
        logger.warning(f"Could not load AI pipeline: {e}")
        pipeline = None
    
    topics = assignment.topics or ["Dynamic Programming", "Greedy Algorithms", "Divide and Conquer"]
    num_q = max(1, assignment.num_questions)
    marks_per_q = max(1, assignment.total_marks // num_q)
    remainder_marks = assignment.total_marks % num_q

    difficulties_sequence = [DifficultyLevel.easy, DifficultyLevel.medium, DifficultyLevel.hard]
    questions_to_add = []

    for i in range(1, num_q + 1):
        topic = topics[(i - 1) % len(topics)]
        # Map question index to difficulty
        if num_q == 1:
            diff_level = DifficultyLevel.medium
        elif i == 1:
            diff_level = DifficultyLevel.easy
        elif i == num_q:
            diff_level = DifficultyLevel.hard
        else:
            diff_level = DifficultyLevel.medium

        q_marks = marks_per_q + (remainder_marks if i == num_q else 0)
        seed = abs(hash(f"{student.id}-{assignment.id}-{i}-{topic}")) % 10000

        q_data = None
        try:
            if pipeline:
                # Attempt generation via AIPipeline with Ollama + RAG
                q_data = await pipeline.generate_question(
                    topic=topic,
                    difficulty=diff_level.value,
                    marks=float(q_marks),
                    variation_seed=seed
                )
            if not q_data or not q_data.get("question_text"):
                q_data = get_fallback_question(topic, diff_level.value, q_marks)
        except Exception as e:
            logger.warning(f"AI pipeline question generation fell back for topic '{topic}': {e}")
            q_data = get_fallback_question(topic, diff_level.value, q_marks)

        source_chunks = q_data.get("source_chunks") or []
        # Ensure chunks have proper formatting
        formatted_chunks = []
        if isinstance(source_chunks, list):
            for c in source_chunks:
                if isinstance(c, dict):
                    formatted_chunks.append({
                        "citation": c.get("metadata", {}).get("topic") or c.get("citation") or f"Introduction to Algorithms - {topic}",
                        "text": c.get("text", "")[:400]
                    })
                elif isinstance(c, str):
                    formatted_chunks.append({"citation": f"Introduction to Algorithms - {topic}", "text": c[:400]})
        if not formatted_chunks:
            formatted_chunks = [{
                "citation": f"Introduction to Algorithms (CLRS) - {topic}",
                "text": f"Authoritative reference material for {topic} from Introduction to Algorithms."
            }]

        q = Question(
            assignment_id=assignment.id,
            student_id=student.id,
            question_number=i,
            question_text=q_data.get("question_text") or f"Explain the core principles and algorithm design for {topic}.",
            marks=q_marks,
            difficulty=diff_level,
            rubric_internal=q_data.get("rubric") or f"Full marks ({q_marks}) for accurate algorithmic definition, correct complexity analysis, and step-by-step proof.",
            ideal_answer=q_data.get("ideal_answer") or f"Optimal algorithm and mathematical proof for {topic} as detailed in Introduction to Algorithms.",
            source_chunks=formatted_chunks
        )
        questions_to_add.append(q)

    if db is not None:
        for q in questions_to_add:
            db.add(q)
        await db.commit()
    else:
        async with AsyncSessionLocal() as session:
            for q in questions_to_add:
                session.add(q)
            await session.commit()

    logger.info(f"Successfully generated {num_q} questions for {student.name}")

