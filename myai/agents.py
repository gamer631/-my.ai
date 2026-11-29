"""Structured workflow helpers: prompts and plans, not autonomous execution."""
from typing import Literal
DOMAIN_STEPS={
 "coding":["Reproduce the issue and identify constraints","Inspect the relevant code and failure","Propose the smallest safe fix","Write tests for the fix","Explain trade-offs and how to run tests"],
 "mathematics":["Restate givens and goal","Select an appropriate method","Show calculations stepwise","Check units and edge cases","Summarize the result"],
 "research":["Define the question and scope","Identify source types and evidence needs","Separate claims from evidence","Compare uncertainty and bias","Summarize with limitations"],
 "business":["Define target customer and pain","Propose a value proposition","Design a low-cost validation experiment","Estimate costs and revenue assumptions","Define success metrics and next steps"],
 "cybersecurity":["Confirm authorization and scope","Map assets and threat model","Use safe verification methods","Document evidence and impact","Prioritize mitigation and retesting"],
 "science":["Define hypothesis and variables","Review known mechanism","Propose safe reproducible method","Analyze observations","State limitations"],
 "logic":["List premises","Clarify definitions","Derive conclusions","Check fallacies and counterexamples","State conclusion"],
 "writing":["Clarify audience and purpose","Outline structure","Draft in appropriate voice","Check clarity and factual consistency","Revise"]
}
def plan(domain:str,task:str):
 domain=domain if domain in DOMAIN_STEPS else "research"
 return {"domain":domain,"task":task,"steps":DOMAIN_STEPS[domain],"execution":"Plan only; no external actions performed."}
