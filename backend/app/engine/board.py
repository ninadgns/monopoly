from app.models.board import (
    Space, Property, Railroad, Utility, Tax, SpaceType, ColorGroup
)

BOARD_SPACES: list[dict] = [
    # 0 - GO
    {"position": 0, "name": "GO", "type": SpaceType.GO},
    # 1 - Mediterranean Avenue (Brown)
    {"position": 1, "name": "Mediterranean Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.BROWN, "price": 60, "house_cost": 50,
     "rents": [2, 10, 30, 90, 160, 250], "mortgage_value": 30},
    # 2 - Community Chest
    {"position": 2, "name": "Community Chest", "type": SpaceType.COMMUNITY_CHEST},
    # 3 - Baltic Avenue (Brown)
    {"position": 3, "name": "Baltic Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.BROWN, "price": 60, "house_cost": 50,
     "rents": [4, 20, 60, 180, 320, 450], "mortgage_value": 30},
    # 4 - Income Tax
    {"position": 4, "name": "Income Tax", "type": SpaceType.TAX, "amount": 0},
    # 5 - Reading Railroad
    {"position": 5, "name": "Reading Railroad", "type": SpaceType.RAILROAD,
     "price": 200, "mortgage_value": 100},
    # 6 - Oriental Avenue (Light Blue)
    {"position": 6, "name": "Oriental Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.LIGHT_BLUE, "price": 100, "house_cost": 50,
     "rents": [6, 30, 90, 270, 400, 550], "mortgage_value": 50},
    # 7 - Chance
    {"position": 7, "name": "Chance", "type": SpaceType.CHANCE},
    # 8 - Vermont Avenue (Light Blue)
    {"position": 8, "name": "Vermont Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.LIGHT_BLUE, "price": 100, "house_cost": 50,
     "rents": [6, 30, 90, 270, 400, 550], "mortgage_value": 50},
    # 9 - Connecticut Avenue (Light Blue)
    {"position": 9, "name": "Connecticut Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.LIGHT_BLUE, "price": 120, "house_cost": 50,
     "rents": [8, 40, 100, 300, 450, 600], "mortgage_value": 60},
    # 10 - Jail (Just Visiting)
    {"position": 10, "name": "Jail / Just Visiting", "type": SpaceType.JAIL},
    # 11 - St. Charles Place (Pink)
    {"position": 11, "name": "St. Charles Place", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.PINK, "price": 140, "house_cost": 100,
     "rents": [10, 50, 150, 450, 625, 750], "mortgage_value": 70},
    # 12 - Electric Company
    {"position": 12, "name": "Electric Company", "type": SpaceType.UTILITY,
     "price": 150, "mortgage_value": 75},
    # 13 - States Avenue (Pink)
    {"position": 13, "name": "States Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.PINK, "price": 140, "house_cost": 100,
     "rents": [10, 50, 150, 450, 625, 750], "mortgage_value": 70},
    # 14 - Virginia Avenue (Pink)
    {"position": 14, "name": "Virginia Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.PINK, "price": 160, "house_cost": 100,
     "rents": [12, 60, 180, 500, 700, 900], "mortgage_value": 80},
    # 15 - Pennsylvania Railroad
    {"position": 15, "name": "Pennsylvania Railroad", "type": SpaceType.RAILROAD,
     "price": 200, "mortgage_value": 100},
    # 16 - St. James Place (Orange)
    {"position": 16, "name": "St. James Place", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.ORANGE, "price": 180, "house_cost": 100,
     "rents": [14, 70, 200, 550, 750, 950], "mortgage_value": 90},
    # 17 - Community Chest
    {"position": 17, "name": "Community Chest", "type": SpaceType.COMMUNITY_CHEST},
    # 18 - Tennessee Avenue (Orange)
    {"position": 18, "name": "Tennessee Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.ORANGE, "price": 180, "house_cost": 100,
     "rents": [14, 70, 200, 550, 750, 950], "mortgage_value": 90},
    # 19 - New York Avenue (Orange)
    {"position": 19, "name": "New York Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.ORANGE, "price": 200, "house_cost": 100,
     "rents": [16, 80, 220, 600, 800, 1000], "mortgage_value": 100},
    # 20 - Free Parking
    {"position": 20, "name": "Free Parking", "type": SpaceType.FREE_PARKING},
    # 21 - Kentucky Avenue (Red)
    {"position": 21, "name": "Kentucky Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.RED, "price": 220, "house_cost": 150,
     "rents": [18, 90, 250, 700, 875, 1050], "mortgage_value": 110},
    # 22 - Chance
    {"position": 22, "name": "Chance", "type": SpaceType.CHANCE},
    # 23 - Indiana Avenue (Red)
    {"position": 23, "name": "Indiana Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.RED, "price": 220, "house_cost": 150,
     "rents": [18, 90, 250, 700, 875, 1050], "mortgage_value": 110},
    # 24 - Illinois Avenue (Red)
    {"position": 24, "name": "Illinois Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.RED, "price": 240, "house_cost": 150,
     "rents": [20, 100, 300, 750, 925, 1100], "mortgage_value": 120},
    # 25 - B&O Railroad
    {"position": 25, "name": "B&O Railroad", "type": SpaceType.RAILROAD,
     "price": 200, "mortgage_value": 100},
    # 26 - Atlantic Avenue (Yellow)
    {"position": 26, "name": "Atlantic Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.YELLOW, "price": 260, "house_cost": 150,
     "rents": [22, 110, 330, 800, 975, 1150], "mortgage_value": 130},
    # 27 - Ventnor Avenue (Yellow)
    {"position": 27, "name": "Ventnor Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.YELLOW, "price": 260, "house_cost": 150,
     "rents": [22, 110, 330, 800, 975, 1150], "mortgage_value": 130},
    # 28 - Water Works
    {"position": 28, "name": "Water Works", "type": SpaceType.UTILITY,
     "price": 150, "mortgage_value": 75},
    # 29 - Marvin Gardens (Yellow)
    {"position": 29, "name": "Marvin Gardens", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.YELLOW, "price": 280, "house_cost": 150,
     "rents": [24, 120, 360, 850, 1025, 1200], "mortgage_value": 140},
    # 30 - Go To Jail
    {"position": 30, "name": "Go To Jail", "type": SpaceType.GO_TO_JAIL},
    # 31 - Pacific Avenue (Green)
    {"position": 31, "name": "Pacific Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.GREEN, "price": 300, "house_cost": 200,
     "rents": [26, 130, 390, 900, 1100, 1275], "mortgage_value": 150},
    # 32 - North Carolina Avenue (Green)
    {"position": 32, "name": "North Carolina Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.GREEN, "price": 300, "house_cost": 200,
     "rents": [26, 130, 390, 900, 1100, 1275], "mortgage_value": 150},
    # 33 - Community Chest
    {"position": 33, "name": "Community Chest", "type": SpaceType.COMMUNITY_CHEST},
    # 34 - Pennsylvania Avenue (Green)
    {"position": 34, "name": "Pennsylvania Avenue", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.GREEN, "price": 320, "house_cost": 200,
     "rents": [28, 150, 450, 1000, 1200, 1400], "mortgage_value": 160},
    # 35 - Short Line Railroad
    {"position": 35, "name": "Short Line Railroad", "type": SpaceType.RAILROAD,
     "price": 200, "mortgage_value": 100},
    # 36 - Chance
    {"position": 36, "name": "Chance", "type": SpaceType.CHANCE},
    # 37 - Park Place (Dark Blue)
    {"position": 37, "name": "Park Place", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.DARK_BLUE, "price": 350, "house_cost": 200,
     "rents": [35, 175, 500, 1100, 1300, 1500], "mortgage_value": 175},
    # 38 - Luxury Tax
    {"position": 38, "name": "Luxury Tax", "type": SpaceType.TAX, "amount": 100},
    # 39 - Boardwalk (Dark Blue)
    {"position": 39, "name": "Boardwalk", "type": SpaceType.PROPERTY,
     "color_group": ColorGroup.DARK_BLUE, "price": 400, "house_cost": 200,
     "rents": [50, 200, 600, 1400, 1700, 2000], "mortgage_value": 200},
]

# Color group sizes for monopoly detection
COLOR_GROUP_SIZES = {
    ColorGroup.BROWN: 2,
    ColorGroup.LIGHT_BLUE: 3,
    ColorGroup.PINK: 3,
    ColorGroup.ORANGE: 3,
    ColorGroup.RED: 3,
    ColorGroup.YELLOW: 3,
    ColorGroup.GREEN: 3,
    ColorGroup.DARK_BLUE: 2,
}

# Building costs per color group
BUILDING_COSTS = {
    ColorGroup.BROWN: 50,
    ColorGroup.LIGHT_BLUE: 50,
    ColorGroup.PINK: 100,
    ColorGroup.ORANGE: 100,
    ColorGroup.RED: 150,
    ColorGroup.YELLOW: 150,
    ColorGroup.GREEN: 200,
    ColorGroup.DARK_BLUE: 200,
}
