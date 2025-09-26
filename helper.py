from wordcloud import WordCloud
import pandas as pd
from collections import Counter
import emoji

def fetch_stats(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['sender'] == selected_user]

    num_messages = df.shape[0]

    words = []
    for message in df['message']:
        words.extend(message.split())

    num_of_media=df[df['message']=='<Media omitted>'].shape[0]

    links = []
    from urlextract import URLExtract
    extractor = URLExtract()

    for message in df['message']:
        links.extend(extractor.find_urls(message))


    return num_messages, len(words),num_of_media,len(links)

  
def most_busy_user(df):
    df=round((df['sender'].value_counts()/df.shape[0])*100,2).reset_index().rename(columns={'index':'name','user':'percent'})
    return df['sender'].value_counts(),df

from wordcloud import WordCloud

def create_word_cloud(selected_user, df):
    # Filter only user messages
    if selected_user != 'Overall':
        df = df[df['sender'] == selected_user]

    # Remove media messages and system events
    df = df[df['message'] != '<Media omitted>']
    df = df[~df['message'].str.contains("joined|left|added|removed|changed", case=False, na=False)]

    # Combine all messages into one string
    text = " ".join(df['message'])

    # Create WordCloud
    wc = WordCloud(width=500, height=300, min_font_size=10, background_color='white')
    return wc.generate(text)

# def most_common_words(selected_user,df):
#     f=open('stop_hinglish.txt','r')
#     stop_words = f.read()

#     if selected_user != 'Overall':
#         df = df[df['sender'] == selected_user]

#     temp=df[df['sender']!='group_notification']
#     temp = df[df['message'] != '<Media omitted>']

#     words=[]

#     for message in temp:
#         for word in message.lower().split():
#             if word not in stop_words:
#                 words.append(words)

#     most_common_df= pd.DataFrame(Counter(words).most_common(20))
#     return most_common_df



from collections import Counter
import pandas as pd
import re

def most_common_words(selected_user, df):
    f=open('stop_hinglish.txt','r')
    stopwords = f.read()

    if selected_user != 'Overall':
        df = df[df['sender'] == selected_user]

    # Remove system and media messages
    df = df[~df['message'].isin(['<Media omitted>'])]
    df = df[~df['message'].str.contains('This message was deleted', na=False)]

    words = []

    for message in df['message']:
        message = re.sub(r'https?://\S+', '', message)  # Remove URLs
        for word in message.lower().split():
            if word not in stopwords and word.isalpha():
                words.append(word)

    # Create DataFrame of top 20 words
    most_common_df = pd.DataFrame(Counter(words).most_common(20), columns=['word', 'count'])

    return most_common_df

import pandas as pd
import emoji
from collections import Counter

def emoji_helper(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['sender'] == selected_user]

    emojis = []

    for message in df['message']:
        if isinstance(message, str):  # make sure message is not NaN or None
            emojis.extend([c for c in message if c in emoji.EMOJI_DATA])  # use updated emoji lib

    if emojis:
        emoji_df = pd.DataFrame(Counter(emojis).most_common(), columns=['emoji', 'count'])
    else:
        emoji_df = pd.DataFrame(columns=['emoji', 'count'])  # empty df to avoid errors

    return emoji_df




def monthly_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['sender'] == selected_user]

    if df.empty:
        return pd.DataFrame(columns=['month_year', 'message_count'])

    df['datetime'] = pd.to_datetime(df['datetime'])

    # Extract year and month for sorting, but format for display
    df['month_year'] = df['datetime'].dt.strftime('%b %Y')  # e.g., Jan 2024
    df['sort_key'] = df['datetime'].dt.to_period('M')

    timeline = df.groupby(['month_year', 'sort_key']).count()['message'].reset_index()
    timeline.rename(columns={'message': 'message_count'}, inplace=True)

    # Sort chronologically using sort_key
    timeline = timeline.sort_values(by='sort_key').drop(columns='sort_key')

    return timeline



def daily_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['sender'] == selected_user]

    if df.empty:
        return pd.DataFrame(columns=['date', 'message_count'])  # empty DataFrame fallback

    # Ensure datetime column is proper datetime
    df['datetime'] = pd.to_datetime(df['datetime'])

    # Extract only the date (no time)
    df['date'] = df['datetime'].dt.date

    # Group by date and count messages
    daily = df.groupby('date').count()['message'].reset_index()
    daily.rename(columns={'message': 'message_count'}, inplace=True)

    return daily



def activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['sender'] == selected_user]

    if df.empty:
        return pd.Series(dtype=int)  # return empty Series safely

    df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
    df.dropna(subset=['datetime'], inplace=True)

    df['day_name'] = df['datetime'].dt.day_name()

    # Optional: to keep the order from Monday to Sunday
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    return df['day_name'].value_counts().reindex(day_order, fill_value=0)

    




def month_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['sender'] == selected_user]

    if df.empty:
        return pd.Series(dtype=int)  # return empty safely

    df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
    df.dropna(subset=['datetime'], inplace=True)

    df['month'] = df['datetime'].dt.month_name()

    # Optional: force order of months
    month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']

    return df['month'].value_counts().reindex(month_order, fill_value=0)



def activity_heatmap(selected_user, df):
   
    if selected_user != 'Overall':
        df = df[df['sender'] == selected_user]

    if df.empty:
        return pd.DataFrame()

    df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
    df.dropna(subset=['datetime'], inplace=True)

    df['day'] = df['datetime'].dt.day_name()
    df['hour'] = df['datetime'].dt.hour

    # Define custom time periods
    def get_period(hour):
        if 0 <= hour < 6:
            return 'Early Morning'
        elif 6 <= hour < 12:
            return 'Morning'
        elif 12 <= hour < 17:
            return 'Afternoon'
        elif 17 <= hour < 21:
            return 'Evening'
        else:
            return 'Night'

    df['period'] = df['hour'].apply(get_period)

    # Create pivot table: day vs period
    heatmap_data = df.pivot_table(index='day', columns='period', values='message',
                                   aggfunc='count', fill_value=0)

    # Ensure days and periods are in proper order
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    period_order = ['Early Morning', 'Morning', 'Afternoon', 'Evening', 'Night']

    heatmap_data = heatmap_data.reindex(index=day_order, columns=period_order)

    return heatmap_data
