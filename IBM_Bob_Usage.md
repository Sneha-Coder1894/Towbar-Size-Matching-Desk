# IBM Bob Usage Guide - Towbar Size Matching Desk

This document outlines how **IBM Bob** was applied to build the **Towbar Size Matching Desk** application.

## 1. Role & Persona Definition
IBM Bob acted as a **Senior Python Desktop Developer** focused on relational lookup logic, equipment matching rules, and validation UI panels in Tkinter.

## 2. Prompt Engineering Strategy
* **Compatibility Lookup Engine:** Instructed Bob to maintain a dictionary mapping aircraft types to their required towbar specifications (pin diameter and shear pin rating).
* **Instant Validation:** Displayed clear compatibility badges (Compatible / Incorrect Pin Size) upon selection.

## 3. Iterative Refinement & Collaboration Workflow
1. **Workspace Layout:** Created a structured selection panel for aircraft models and towbar options.
2. **Matching Rules:** Implemented rule checks verifying nose gear socket compatibility.
3. **Report Export:** Added summary export functions generating equipment verification logs.

## 4. Verification & Testing
Tested compatibility matching logic across all aircraft and towbar combinations.