# features to remove
removed agent and company cuz alot of noise and sparsity and missing values
removed reservation status and date, IsCancelled as they are target leakages and future outcomes
# replace missing values with?
numerical constant 0 for meaning like children
median for continuos skewed
mean for other
categorical 'missing' if meaningful and or alot, mode if not affect and little
# invalid data
remove zero guests, negative numbers, and very extreme outliers
# duplicates
remove as they will create artificial clusters as we are using distance based algorithms
#