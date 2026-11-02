#this is only for regression for now, should add all the other models and a way to set the values of these lists from a config file
numeric_features = ["ArrivalDateYear", "LeadTime", "Adults", "Children", "StaysInWeekendNights", "StaysInWeekNights"]
categorical_features = ["Meal", "ReservedRoomType", "MarketSegment"]

def get_features(dataset):
    return dataset[numeric_features + categorical_features], dataset['ADR'], numeric_features, categorical_features