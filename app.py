import streamlit as st

st.sidebar.title("WhatsApp Chat Analyzer")
import streamlit as st
import pandas as pd
from io import StringIO
import preprocess,helper
import matplotlib.pyplot as plt 

uploaded_file = st.sidebar.file_uploader("Choose a file")
if uploaded_file is not None:
    # To read file as bytes:
    bytes_data = uploaded_file.getvalue()
    data=bytes_data.decode("utf=8")

    # st.text(data)
    df=preprocess.preprocess(data)

    # st.dataframe(df)

    user_list=df['sender'].unique().tolist()
    # user_list.remove('group_notification')
    user_list.sort()
    user_list.insert(0,"Overall")


    selected_user=st.sidebar.selectbox("show analysis wrt",user_list)

    # selected_option = st.sidebar.selectbox("Select View", ["Show Analysis"])
    if st.sidebar.button("Show Analysis"):
        # Your analysis code


        num_messages,words,num_of_media,links=helper.fetch_stats(selected_user,df)
        


        st.title('Top statistics')
        col1 , col2, col3, col4 =st.columns(4)

        with col1:
            st.header("Total Messages")
            st.title(num_messages)

        with col2:
            st.header("Total words")
            st.title(words)

        with col3:
            st.header("Media messages")
            st.title(num_of_media)

        with col4:
            st.header("Total links")
            st.title(links)


        


        if selected_user=='Overall':
            st.title("Most busiest user")
            x=helper.most_busy_user(df)
            fig,ax=plt.subplots()
            
            col1,col2=st.columns(2)

            with col1:
                x,new_df = helper.most_busy_user(df)  # Get top users (Series with index=sender, value=count)

                import matplotlib.pyplot as plt

                fig, ax = plt.subplots(figsize=(8, 5))  # Use a reasonable size
                ax.bar(x.index, x.values, color='skyblue')
    
                ax.set_title("Most Active Users")
                ax.set_xlabel("Users")
                ax.set_ylabel("Message Count")

                plt.xticks(rotation=45, ha='right')
                plt.tight_layout()

                st.pyplot(fig)
            with col2:
                st.dataframe(new_df)


            wc = helper.create_word_cloud(selected_user, df)

            fig, ax = plt.subplots()
            ax.imshow(wc, interpolation='bilinear')
            ax.axis('off')

            st.pyplot(fig)


            most_common_df=helper.most_common_words(selected_user,df)

            fig,ax=plt.subplots()
            ax.barh(most_common_df['word'], most_common_df['count'])  

            plt.xticks(rotation='vertical')
            st.title('Most common words')
            st.pyplot(fig)
            # st.dataframe(most_common_df)


            emoji_df=helper.emoji_helper(selected_user,df)
            st.title('Emoji analysis')
            col1,col2=st.columns(2)

            with col1:
                st.dataframe(emoji_df)
            with col2:
                fig, ax = plt.subplots()

                # Pass counts first, labels second
                ax.pie(emoji_df['count'].head(), labels=emoji_df['emoji'].head(), startangle=90, autopct='%1.1f%%')

                ax.set_title("Emoji Usage Share")
                st.pyplot(fig)

            
            st.title('Timeline')
            col1,col2=st.columns(2)


            with col1:
                monthly_df = helper.monthly_timeline(selected_user, df)
                st.title('Monthly message timeline')
                if not monthly_df.empty:
                    fig, ax = plt.subplots()
                    ax.plot(monthly_df['month_year'], monthly_df['message_count'], color='skyblue', marker='o')
                # ax.set_title("Monthly Message Timeline")
                    ax.set_xlabel("Month")
                    ax.set_ylabel("Messages")
                    plt.xticks(rotation=45)
                    plt.tight_layout()
                    st.pyplot(fig)
                else:
                    st.write("No monthly message data available.")




            with col2:
                daily_df = helper.daily_timeline(selected_user, df)
                st.title('Daily message timeline')
                if not daily_df.empty:
                    fig, ax = plt.subplots()
                    ax.plot(daily_df['date'], daily_df['message_count'], color='skyblue', marker='o')
                # ax.set_title("Daily Message Timeline")
                    ax.set_xlabel("Date")
                    ax.set_ylabel("Messages")
                    plt.xticks(rotation=45)
                    plt.tight_layout()
                    st.pyplot(fig)
                else:
                    st.write("No daily message data available.")









            st.title('Activity map')
            col1,col2=st.columns(2)

            with col1:
                st.header("Most busy day")
                busy_day=helper.activity_map(selected_user, df)
                fig,ax=plt.subplots()
                ax.bar(busy_day.index,busy_day.values)
                st.pyplot(fig)

            with col2:
                st.header("Most busy month")
                busy_month=helper.month_activity_map(selected_user, df)
                fig,ax=plt.subplots()
                ax.bar(busy_month.index,busy_month.values)
                st.pyplot(fig)




            import seaborn as sns
           

            st.header("Activity Heatmap by Day and Time Period")

            heatmap_data = helper.activity_heatmap(selected_user, df)

            if not heatmap_data.empty:
                fig, ax = plt.subplots(figsize=(10, 6))
                sns.heatmap(heatmap_data, cmap="YlGnBu", linewidths=0.5, annot=True, fmt='d', ax=ax)
                # ax.set_title("Messages by Day and Time Period")
                ax.set_xlabel("Time Period")
                ax.set_ylabel("Day of the Week")
                st.pyplot(fig)
            else:
                st.write("No activity data available for heatmap.")

