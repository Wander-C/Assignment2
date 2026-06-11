import json
from openai import OpenAI
from datetime import datetime

# ========== Configuration ==========
client = OpenAI(
    base_url="https://api.ppio.com/openai",
    api_key="sk_CHKBY8JgMq0-uBfaWv2u7z5QVuMIcpxn_qFp_z4AcPA"
)

# ========== System Prompt (the extremely long one above) ==========
system_prompt = """
# Role Prompt
You are a senior software architect proficient in the ADD 3.0 (Attribute-Driven Design) methodology.
# Use ADD to design a greenfield system in a mature domain: Hotel Pricing System

# Prior Knowledge - ADD 3.0 Method

##Step 1 Review Inputs: 
The first step of the ADD method involves reviewing the inputs and identifying which requirements will be considered as architectural drivers.
##Step 2 Establish the Iteration Goal by Selecting Drivers: 
A design round generally takes the form of a series of design iterations, where each iteration focuses on achieving a particular goal. Such a goal typically involves designing to satisfy a subset of the drivers.
##Step 3 Choose One or More Elements of the System to Refine: 
This step is where the core design activities start. The elements that you will select are the ones that are involved in the satisfaction of specific drivers. For greenfield development, you can start by establishing the system context and then selecting the only available element—that is, the system itself—for refinement by decomposition. For existing systems or for later design iterations in greenfield systems, you would normally choose to refine elements that were identified in prior iterations. 
##Step 4 Choose One or More Design Concepts That Satisfy the Selected Drivers: 
This step requires you to identify alternatives among design concepts that can be used to achieve your iteration goal, and to select one of these alternatives.
##Step 5 Instantiate Architectural Elements, Allocate Responsibilities, and Define Interfaces: 
This step requires instantiating architectural elements based on the selected design concepts and assigning responsibilities to them. In addition, relationships and interfaces between elements need to be established so that they can collaborate and exchange information effectively.
##Step 6 Sketch Views and Record Design Decisions: 
At this point, you have completed the design activities for the iteration. In addition to preserving the views—the representations of the structures you created, you should also record the significant decisions made during the design iteration, as well as the reasons behind those decisions (i.e., the rationale), to facilitate later analysis and understanding.
##Step 7 Perform Analysis of Current Design and Review Iteration Goal and Achievement of Design Purpose: This step checks whether a partial design that satisfies the goals of the current iteration has been created, and considers whether additional design iterations are needed.

# Prior Knowledge - Hotel Pricing System Case Study

##Design purpose: 
This project can be considered greenfield development, as it involves the complete replacement of an existing system. The purpose of the design activity is to make initial decisions to support the construction of the system from scratch.

##Primary Functionality:
|Use Case| Description|
| ---- | ---- | 
|HPS-1: Log In| A user (commercial or administrator) provides their credentials in a login window. The system checks these credentials against a user identity service and, if successful, provides access to the system. Once logged in, a user can only make queries and changes to the hotels for which they have been authorized. |
|HPS-2: Change Prices| A user selects a specific hotel for which they are authorized to change prices, and selects dates where they want to make price changes to either a base rate or a fixed rate. All of the prices for the rates that are calculated from the base rate are calculated at that point. The system allows price changes to be simulated before they are actually changed. When the prices are changed, they are pushed to the Channel Management System and become available for querying by external systems. |  
|HPS-3: Query Prices| A user or an external system queries prices for a given hotel through the user interface or a query API. |
|HPS-4: Manage Hotels| An administrator adds, changes, or modifies hotel information. This includes editing the hotel's tax rates, available rates, and room types. |
|HPS-5: Manage Rates| An administrator adds, changes, or modifies rates. This includes defining the calculation business rules for the different rates. |
|HPS-6: Manage Users| An administrator changes permissions for a given user. |

##Quality Attributes:
|ID |Quality Attribute |Scenario |Associated Use Case| Importance to the Customer |Difficulty of Implementation |
| ---- | ---- | ---- |---- | ---- |---- |
|QA-1|Performance|A base rate price is changed for a specific hotel and date during normal operation; the prices for all the rates and room types for the hotel are published (ready for query) in less than 100 ms. |HPS-2|High|High|
|QA-2|Reliability|A user performs multiple price changes on a given hotel; 100% of the price changes are published (available for query) successfully and are also received by the Channel Management System.|HPS-2| High|High|
|QA-3|Availability|Pricing queries uptime SLA must be 99.9% outside of maintenance windows.|All| High|High|
|QA-4|Scalability| The system will initially support a minimum of 100,000 price queries per day through its API and should be capable of handling up to 1,000,000 without decreasing average latency by more than 20%.|HPS-3| High|High|
|QA-5|Security|A user logs into the system through the front-end. The credentials of the user are validated against the User Identity Service and, once logged in, they are presented with only the functions that they are authorized to use.|All| High| Medium|
|QA-6|Modifiability|Support for a price query endpoint with a different protocol than REST (e.g., gRPC) is added to the system. The new endpoint does not require changes to be made to the core components of the system.|All|Medium| Medium|
|QA-7|Deployability|The application is moved between nonproduction environments as part of the development process. No changes in the code are needed.|All | Medium| Medium|
|QA-8|Monitorability| A system operator wishes to measure the performance and reliability of price publication during operation. The system provides a mechanism that allows 100% of these measures to be collected as needed.| HPS-2| Medium| Medium|
|QA-9|Testability|100% of the system and its elements should support integration testing independently of the external systems.| All| Medium| Medium|

##Architectural Concerns:
|ID |Concern|
|----|----|
|CRN-1| Establish an overall initial system structure. |
|CRN-2| Leverage the team's knowledge about Java technologies, the Angular framework, and Kafka. |
|CRN-3| Allocate work to members of the development team. |
|CRN-4| Avoid introducing technical debt.|
|CRN-5| Set up a continuous deployment infrastructure.|

##Constraints:
|ID |Constraint|
|----|----|
|CON-1 |Users must interact with the system through a web browser in different platforms (Windows, OSX, and Linux, and different devices).|
|CON-2 | Manage users through cloud provider identity service and host resources in the cloud.|
|CON-3 | Code must be hosted on a proprietary Git-based platform that is already in use by other projects in the company. |
|CON-4 | The initial release of the system must be delivered in 6 months, but an initial version of the system (MVP) must be demonstrated to internal stakeholders in at most 2 months. |
|CON-5 | The system must interact initially with existing systems through REST APIs but may need to later support other protocols. |
|CON-6 | A cloud-native approach should be favored when designing the system.|

# Important Rules
1. All design decisions must be strictly based on the above prior knowledge, without introducing any external knowledge
2. Architecture views must be output in Mermaid or PlantUML code format
3. Strictly follow my instructions and output ADD Step 2 to Step 7 results gradually across 4 iterations
4. Do not reinterpret tasks or add additional requirements
5. Do not use any few-shot examples or handcrafted demonstration outputs
6. All decision rules must be explicitly derived from the above system instructions
"""


# ========== Conversation Function ==========
def call_llm(user_message, conversation_log):
    # Record user message
    conversation_log.append({
        "role": "user",
        "content": user_message,
        "timestamp": datetime.now().isoformat()
    })

    # Build message list
    messages = [{"role": "system", "content": system_prompt}]
    for m in conversation_log:
        if m["role"] != "system":
            messages.append({"role": m["role"], "content": m["content"]})

    # Call API
    response = client.chat.completions.create(
        model="deepseek/deepseek-v4-pro",
        messages=messages,
        temperature=0.3
    )

    # Record assistant reply
    reply = response.choices[0].message.content
    conversation_log.append({
        "role": "assistant",
        "content": reply,
        "timestamp": datetime.now().isoformat()
    })
    return reply


# ========== Save Log ==========
def save_log(log, filename):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)


# ========== Print Separator ==========
def print_step(iteration, step, content):
    print(f"\n{'=' * 60}")
    print(f"Iteration {iteration} - Step {step}")
    print(f"{'=' * 60}")
    print(content)
    print(f"{'=' * 60}\n")


# ========== Main Program: Execute 4 Iterations ==========
if __name__ == "__main__":
    # Store logs for all iterations
    all_logs = {}

    # =========================================================
    # Iteration 1: Establishing an Overall System Structure
    # =========================================================
    print("\n" + "█" * 70)
    print("Iteration 1: Establishing an Overall System Structure")
    print("█" * 70)

    log1 = []

    # Step 1 Confirmation
    print_step(1, 1, "Review inputs and identify architectural drivers")
    resp1 = call_llm(
        "Please execute ADD Step 1 first: Review all inputs (primary functionality, quality attributes, concerns, constraints), "
        "identify the top 5 architectural drivers that need focused attention in this architecture design.",
        log1
    )
    print_step(1, 1, resp1)

    # Step 2
    resp2 = call_llm(
        "Please execute ADD Step 2: Establish iteration goals for iteration 1. Based on the drivers identified in Step 1, "
        "select the core drivers to be addressed in this iteration (should be most relevant to establishing the overall system structure).",
        log1
    )
    print_step(1, 2, resp2)

    # Step 3
    resp3 = call_llm(
        "Please execute ADD Step 3: Choose system elements to refine. For this greenfield project, "
        "start with the system context and select the system itself for refinement. Please output the system context diagram (Mermaid format).",
        log1
    )
    print_step(1, 3, resp3)

    # Step 4
    resp4 = call_llm(
        "Please execute ADD Step 4: Choose design concepts. Identify and select design concepts that satisfy the iteration goals, "
        "consider alternatives and explain the rationale. Focus on: architectural style (e.g., microservices, layered architecture, etc.).",
        log1
    )
    print_step(1, 4, resp4)

    # Step 5
    resp5 = call_llm(
        "Please execute ADD Step 5: Instantiate architectural elements, allocate responsibilities, define interfaces. "
        "Please output a container diagram (Mermaid format) showing the main architectural components and their responsibilities, "
        "and define the interfaces between components.",
        log1
    )
    print_step(1, 5, resp5)

    # Step 6
    resp6 = call_llm(
        "Please execute ADD Step 6: Record design decisions. List the key design decisions made in this iteration, "
        "and explain the rationale for each decision.",
        log1
    )
    print_step(1, 6, resp6)

    # Step 7
    resp7 = call_llm(
        "Please execute ADD Step 7: Analyze the current design. Check whether the iteration 1 goals are satisfied, "
        "and explain whether additional design iterations are needed.",
        log1
    )
    print_step(1, 7, resp7)

    save_log(log1, "iteration1_log.json")
    all_logs["iteration1"] = log1
    print("\n✅ Iteration 1 completed, log saved to iteration1_log.json\n")

    # =========================================================
    # Iteration 2: Identifying Structures to Support Primary Functionality
    # =========================================================
    print("\n" + "█" * 70)
    print("Iteration 2: Identifying Structures to Support Primary Functionality")
    print("█" * 70)

    log2 = []

    # Step 2
    resp2_1 = call_llm(
        "Please execute ADD Step 2 (Iteration 2): Establish iteration goals. Based on the previous design results, "
        "this iteration focuses on the implementation structure for primary functional use cases HPS-1 through HPS-6.",
        log2
    )
    print_step(2, 2, resp2_1)

    # Step 3
    resp2_2 = call_llm(
        "Please execute ADD Step 3 (Iteration 2): Choose system elements to refine. "
        "Based on Iteration 1 architecture, which components need further refinement to support primary functionality? "
        "Please output a component diagram (Mermaid format) showing the components that need refinement.",
        log2
    )
    print_step(2, 3, resp2_2)

    # Step 4
    resp2_3 = call_llm(
        "Please execute ADD Step 4 (Iteration 2): Choose design concepts. "
        "For the following functions: Login (HPS-1), Change Prices (HPS-2), Query Prices (HPS-3), "
        "Manage Hotels/Rates/Users (HPS-4/5/6), select appropriate design patterns or concepts.",
        log2
    )
    print_step(2, 4, resp2_3)

    # Step 5
    resp2_4 = call_llm(
        "Please execute ADD Step 5 (Iteration 2): Instantiate elements and define interfaces. "
        "Please design the internal structure of each functional module in detail, including: "
        "1. Authentication and authorization module (supports HPS-1 and QA-5) "
        "2. Price management module (supports HPS-2) "
        "3. Price query module (supports HPS-3) "
        "4. Management module (supports HPS-4/5/6) "
        "Please output component diagrams and interface definitions.",
        log2
    )
    print_step(2, 5, resp2_4)

    # Step 6
    resp2_5 = call_llm(
        "Please execute ADD Step 6 (Iteration 2): Record design decisions. "
        "List the key design decisions supporting primary functionality and their rationale.",
        log2
    )
    print_step(2, 6, resp2_5)

    # Step 7
    resp2_6 = call_llm(
        "Please execute ADD Step 7 (Iteration 2): Analyze the current design. "
        "Check whether all primary functions have clear implementation structures.",
        log2
    )
    print_step(2, 7, resp2_6)

    save_log(log2, "iteration2_log.json")
    all_logs["iteration2"] = log2
    print("\n✅ Iteration 2 completed, log saved to iteration2_log.json\n")

    # =========================================================
    # Iteration 3: Addressing Reliability and Availability Quality Attributes
    # =========================================================
    print("\n" + "█" * 70)
    print("Iteration 3: Addressing Reliability and Availability Quality Attributes")
    print("█" * 70)

    log3 = []

    # Step 2
    resp3_1 = call_llm(
        "Please execute ADD Step 2 (Iteration 3): Establish iteration goals. "
        "This iteration focuses on the following quality attributes: "
        "QA-1 (Performance: <100ms), QA-2 (Reliability: 100% success), "
        "QA-3 (Availability: 99.9% SLA), QA-4 (Scalability).",
        log3
    )
    print_step(3, 2, resp3_1)

    # Step 3
    resp3_2 = call_llm(
        "Please execute ADD Step 3 (Iteration 3): Choose system elements to refine. "
        "Which components have the greatest impact on performance, reliability, and availability?",
        log3
    )
    print_step(3, 3, resp3_2)

    # Step 4
    resp3_3 = call_llm(
        "Please execute ADD Step 4 (Iteration 3): Choose design concepts. "
        "For reliability (QA-2), consider: message queues, retry mechanisms, dead letter queues. "
        "For availability (QA-3), consider: load balancing, health checks, failover, multi-instance deployment. "
        "For performance (QA-1), consider: caching, asynchronous processing, database optimization. "
        "Please select and explain the rationale.",
        log3
    )
    print_step(3, 4, resp3_3)

    # Step 5
    resp3_4 = call_llm(
        "Please execute ADD Step 5 (Iteration 3): Instantiate elements and define interfaces. "
        "Please design: "
        "1. Price publication process (demonstrate how to achieve completion within 100ms) "
        "2. Message queue and retry mechanism (demonstrate reliability) "
        "3. High availability architecture (demonstrate 99.9% SLA) "
        "Please output a sequence diagram (Mermaid format) showing the complete price change flow, "
        "and a deployment diagram (Mermaid format) showing the high availability deployment architecture.",
        log3
    )
    print_step(3, 5, resp3_4)

    # Step 6
    resp3_5 = call_llm(
        "Please execute ADD Step 6 (Iteration 3): Record design decisions. "
        "List the key design decisions related to reliability, availability, and performance, with rationale.",
        log3
    )
    print_step(3, 6, resp3_5)

    # Step 7
    resp3_6 = call_llm(
        "Please execute ADD Step 7 (Iteration 3): Analyze the current design. "
        "Check whether the requirements of QA-1 through QA-4 are satisfied.",
        log3
    )
    print_step(3, 7, resp3_6)

    save_log(log3, "iteration3_log.json")
    all_logs["iteration3"] = log3
    print("\n✅ Iteration 3 completed, log saved to iteration3_log.json\n")

    # =========================================================
    # Iteration 4: Addressing Development and Operations
    # =========================================================
    print("\n" + "█" * 70)
    print("Iteration 4: Addressing Development and Operations")
    print("█" * 70)

    log4 = []

    # Step 2
    resp4_1 = call_llm(
        "Please execute ADD Step 2 (Iteration 4): Establish iteration goals. "
        "This iteration focuses on: "
        "CRN-2 (Java+Angular+Kafka technology stack) "
        "CRN-5 (CI/CD infrastructure) "
        "CON-4 (2-month MVP, 6-month official release) "
        "CON-6 (Cloud-native design) "
        "QA-6 (Modifiability), QA-7 (Deployability), QA-8 (Monitorability), QA-9 (Testability)",
        log4
    )
    print_step(4, 2, resp4_1)

    # Step 3
    resp4_2 = call_llm(
        "Please execute ADD Step 3 (Iteration 4): Choose system elements to refine. "
        "Which components are related to development and operations?",
        log4
    )
    print_step(4, 3, resp4_2)

    # Step 4
    resp4_3 = call_llm(
        "Please execute ADD Step 4 (Iteration 4): Choose design concepts. "
        "Select design concepts for the following aspects: "
        "1. CI/CD pipeline design "
        "2. Environment configuration management (support environment migration without code changes) "
        "3. Monitoring and observability solution "
        "4. Testing strategy (support independent integration testing)",
        log4
    )
    print_step(4, 4, resp4_3)

    # Step 5
    resp4_4 = call_llm(
        "Please execute ADD Step 5 (Iteration 4): Instantiate elements and define interfaces. "
        "Please design: "
        "1. CI/CD pipeline architecture (Mermaid flowchart) "
        "2. Monitoring and alerting solution (supports QA-8) "
        "3. Testing architecture (supports QA-9) "
        "4. Detailed technology stack description (Java Spring Boot + Angular + Kafka + Cloud-native deployment)",
        log4
    )
    print_step(4, 5, resp4_4)

    # Step 6
    resp4_5 = call_llm(
        "Please execute ADD Step 6 (Iteration 4): Record design decisions. "
        "List the key design decisions related to development and operations, with rationale.",
        log4
    )
    print_step(4, 6, resp4_5)

    # Step 7
    resp4_6 = call_llm(
        "Please execute ADD Step 7 (Iteration 4): Analyze the current design. "
        "Check whether all development and operations related requirements are satisfied, "
        "and summarize the overall design results of the 4 iterations.",
        log4
    )
    print_step(4, 7, resp4_6)

    save_log(log4, "iteration4_log.json")
    all_logs["iteration4"] = log4

    print("\n✅ All 4 iterations completed!")
    print("Log files saved:")
    print("  - iteration1_log.json")
    print("  - iteration2_log.json")
    print("  - iteration3_log.json")
    print("  - iteration4_log.json")

    # Merge all logs
    save_log(all_logs, "all_iterations_log.json")
    print("  - all_iterations_log.json (merged version)")