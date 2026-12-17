# Personal Recipe and Meal Planner

A terminal-based Python program for saving recipes, planning weekly meals, and preparing a shopping list.

## Features

- Add recipes with ingredients, quantities, units, and optional cooking instructions.
- View or delete saved recipes.
- Plan breakfast, lunch, and dinner for each day of the week.
- Move to previous or upcoming weeks.
- Replace or clear planned meals.
- Generate a shopping list from the recipes scheduled for the displayed week.

## Getting started

Requires Python 3.8 or later. Only the Python standard library is used.

```bash
python3 planner.py
```

Start by adding a recipe, then select a date and meal slot to plan it. The application creates and updates `meals.json` in the same folder to save your recipes and plans.

## Notes

Ingredient amounts can be whole numbers, decimals, or fractions such as `1/3`. The shopping list adds quantities only when the ingredient name and unit match. Each planned meal counts as one full recipe; the program does not adjust for servings or calculate nutrition.

This is an offline personal planning project, not a nutrition or dietary advice service.
