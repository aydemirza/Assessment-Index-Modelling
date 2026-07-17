#Here is my thought process for completing this assessment. I will put comments to most of the lines I create so that you can understand the process clearly. 
#I checked the main.py file and the input data. Also checked what the end result should be. 
# I need to first create the contents of the IndexModel object, since we will be calling for an instance of it in the main.py file. 

import datetime as dt
import pandas as pd #import pandas to make the necessary calculations 

class IndexModel:
    def __init__(self) -> None:
        self.stock_prices = pd.read_csv('data_sources/stock_prices.csv', parse_dates=['Date'], dayfirst=True)
        #the csv file is read and Date column is formatted as dd-mm-yyyy, since that is how the data is structured. 
        
        self.output_table = pd.DataFrame(columns=['Date', 'index_level'])
        #create the dataframe for the output table that will contain final index levels. 
        


    def calc_index_level(self, start_date: dt.date, end_date: dt.date) -> None:
        stock_data = self.stock_prices.copy()
        #created a new DataFrame called stock_data and put stock prices there. We will make the modifications to this object. 
        
        date_column = stock_data['Date'].dt.date
        #since parameters start_date and end_date are in a datetime format, I am converting the format of the Date column to the same format. 

        filtered_prices = stock_data[(date_column >= start_date)  & (date_column <= end_date)].copy()
        #now we only have the prices in our range. 

        first_date = filtered_prices.iloc[0]['Date'] 
        #select the first row of Date column in our new filtered_prices table

        self.output_table.loc[0] = [first_date, 100.0]
        #we have created an empty table inside the initilization, we will add the first date and the index level to it. Index starts at 100
        #we have the table created with one value now.


        all_previous_dates = stock_data[stock_data['Date'] < first_date]
        #extract the rows before the first day of the index. Then we will only take the highest one which is just one value before than our first_date.

        previous_date = all_previous_dates['Date'].max()
        #only keep the date value of the previous date

        previous_prices_1 = stock_data[stock_data['Date'] == previous_date]
        #find the row where previous date is located and assign it to a variable
    
        previous_prices = previous_prices_1.iloc[0]
        #only keep the first row

        only_prices = previous_prices.drop('Date').astype(float)
        #drop the date and keep only prices and names of stocks. Converted into a float because it tries to fidn the largeest of a string otherwise

        top_three_stocks = only_prices.nlargest(3)
        # take a look at the prices and determine the largest 3 stocks in this particular date. 

        selected_stocks = top_three_stocks.index.to_list()
        #we are left with the names of the stocks selected. We will call this selected_stocks. We will create a list of these stock names. 
        
        weights = [0.5,0.25,0.25]



        for row in range(1, len(filtered_prices)): #the loop should start from the second row and run until all the rows are finished in our requested range, there are 262 rows.
            
            yesterday = filtered_prices.iloc[row - 1] #for rows=1, rows-1 will be 0 and we will access the 0th index row.
            today = filtered_prices.iloc[row  ] #for rows=1, rows will be 1 and we will access the 1st index row.

           
            today_is_first_day_of_month = yesterday['Date'].month != today['Date'].month
            #since each day here is a trading day, each one is a business day. Therefore I will only calculate when the month changes
            #yesterdays month is different than today's month -- assign it to a variable as True or False (to be used later)

            yesterday_prices = yesterday[selected_stocks].astype(float)
            #from the whole row of yesterday, only select the 'selected stocks' as we determined earlier. 

            todays_prices = today[selected_stocks].astype(float)
            #do the same for today's as well. 



            todays_return =(todays_prices/yesterday_prices) - 1
            #we calculate the return here. This is price return of top 3 stocks and names of stocks 





            # fifty_percent_stock = todays_return.iloc[0] * 0.50
            # twenty_five_percent_stock_first = todays_return.iloc[1] * 0.25
            # twenty_five_percent_stock_second = todays_return.iloc[2] * 0.25
            #todays_index_return = fifty_percent_stock + twenty_five_percent_stock_first + twenty_five_percent_stock_second




            #I tried rebalancing the index this way but it didn't quite work. The output table was fine for the first couple entries but then it started to differ. That is why I used a different approach than this. 
            # the problem was that I was rebalancing the index each day and setting the weights equal to 0.5,0.25,0.25 everytime the loop runs, so the stocks weights wouldn't actually change when the stock values change.  
            #That is why I changed this to soemthing that would allow me to keep weights dynamic during the month. But it should change at the rebalancing date. 




            first_stock = todays_return.iloc[0] * weights[0] #get the first stock's return and apply the initial weights, do the same for the others as well. 
            second_stock = todays_return.iloc[1] * weights[1]
            third_stock = todays_return.iloc[2] * weights[2]
            
            todays_index_return = first_stock + second_stock + third_stock
            #we now have the total index return after summing up all returns. 

            
            yesterdays_index_level = self.output_table.loc[row-1, 'index_level'] #retrieve the yesterday's index level from the table we created and assign it to a variable. 
            todays_index_level = yesterdays_index_level * (1 + todays_index_return) #today's index level is just yesterday's times the todays index return.
            
            
            

            self.output_table.loc[row] = [ today['Date']  ,todays_index_level] 
            # we will save this in the output table. Since we started the loop from row =1, we will start writing on it starting from index = 1, we have index level = 100 in the 0th index. This is an example for the first iteration only. 
            #in each iteration write the today's date and corresponding index level 
            #this is what builds the table that we will export later on.
            
            
            #the following is for allowing weights to change during the month. 

            first_stocks_value = weights[0] * (1+ todays_return.iloc[0]) #first stocks value in the index becomes its previous weight x how much it grew. 
            #these are not final weights, these will be used to calculate the weights. Normally, in a weight calcualtion we would just take the final value and divide it by the total value. 
            # we can't do this here because we are trying to go from previous weights and growth rate (return) to the current weights. 
            # maybe there is an easier way but this is what I could come up with for now. 

            second_stocks_value = weights[1] * (1+ todays_return.iloc[1]) 
            third_stocks_value = weights[2] * (1+ todays_return.iloc[2])
            

            total_value = first_stocks_value +  second_stocks_value+ third_stocks_value 

            weight_1 = first_stocks_value / total_value #now we find the final weights
            weight_2 = second_stocks_value / total_value
            weight_3 = third_stocks_value / total_value
                                    
            weights = [weight_1,weight_2,weight_3] #weights are reassigned so that in each iteration they can move, they are not static. 
            #we just need to update the weights to original states in the rebalancing period.


            #this section is for rebalancing. if today is the first day of the month, we enter this block. 
            if today_is_first_day_of_month:
                new_stock_selection = yesterday.drop('Date').astype(float)
                #since today is the beginning of a new month, we will take the prices of yesterday to rebalance the index. 
                #drop the date column so that we are left with the stock names only. 

                top_three_stocks = new_stock_selection.nlargest(3)
                #change top three stocks to the new selection. It currently has the names and prices. 
                selected_stocks = top_three_stocks.index.to_list() 
                # now we extract the index of this to be left with only names of stocks becasue top three stocks has stock names and prices currently.
                weights = [0.5, 0.25, 0.25]
        



        

    def export_values(self, file_name: str) -> None:
        
        self.output_table.to_csv(file_name, index=False )
        
