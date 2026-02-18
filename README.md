# Automatic Coffee Calculator
This calculator will take in a volume of water that the user wants to brew with, automatically adjust it for kettle retention, and then allow the user to calculate the water chemistry based on profiles.

## Volume Calculations
It is assumed that the kettle retains around 25 mL of water. This amount is added to the total amount of water such that the water chemistry is as expected. The water retention of the coffee is also calculated with the assumption that each gram of ground coffee retains two grams of water.

## Water Chemistry Profiles
The calculator allows the user to add water profiles by providing the alkalinity and hardness of the water as PPM as CaCO3. These profiles persist in a local JSON file.

## Coffee Dose Calculation
This calculator will automatically output the amount of coffee needed to reach a standard strength of 60 g of ground coffee per liter of water. This will be made an active option in the future, but for now it is static in the code.
