import praw
from dotenv import load_dotenv
import os
import csv
import time
import datetime

load_dotenv()

reddit = praw.Reddit(
    client_id=os.getenv('REDDIT_CLIENT_ID'),
    client_secret=os.getenv('REDDIT_CLIENT_SECRET'),
    user_agent="script:ParalympicsData:1.0 (by /u/thugged_life)"
)

def collect_paralympics_data(max_records=60000):
    """Collect Olympics data distributed across 2012-2025"""

    search_terms = [
        "Olympics", "Olympic athlete", "Olympic games",
        "Summer Olympics", "Winter Olympics",
        "Olympic champion", "Olympic medal",
        "London Olympics", "London 2012",
        "Rio Olympics", "Rio 2016",
        "Tokyo Olympics", "Tokyo 2020", "Tokyo 2021",
        "Paris Olympics", "Paris 2024",
        "Sochi Olympics", "Sochi 2014",
        "PyeongChang Olympics", "PyeongChang 2018",
        "Beijing Olympics", "Beijing 2022",
    ]
    
    subreddits = [
        "olympics", "sports", "swimming", "trackandfield",
        "unpopularopinion", "changemyview", "askreddit",
        "news", "worldnews"
    ]

    # SOLUTION 1: Search by time periods to get historical data
    time_periods = [
        (datetime.datetime(2012, 1, 1), datetime.datetime(2013, 12, 31)),  # 2012-2013
        (datetime.datetime(2014, 1, 1), datetime.datetime(2015, 12, 31)),  # 2014-2015
        (datetime.datetime(2016, 1, 1), datetime.datetime(2017, 12, 31)),  # 2016-2017
        (datetime.datetime(2018, 1, 1), datetime.datetime(2019, 12, 31)),  # 2018-2019
        (datetime.datetime(2020, 1, 1), datetime.datetime(2021, 12, 31)),  # 2020-2021
        (datetime.datetime(2022, 1, 1), datetime.datetime(2023, 12, 31)),  # 2022-2023
        (datetime.datetime(2024, 1, 1), datetime.datetime(2025, 12, 31)),  # 2024-2025
    ]

    all_data = []
    total_records = 0
    records_per_period = max_records // len(time_periods)  # Distribute evenly
    
    for start_date, end_date in time_periods:
        if total_records >= max_records:
            break
        
        period_records = 0
        print(f"\n📅 Searching {start_date.year}-{end_date.year} period...")
        
        for subreddit_name in subreddits:
            if period_records >= records_per_period or total_records >= max_records:
                break
                
            print(f"  Searching in r/{subreddit_name}...")
            subreddit = reddit.subreddit(subreddit_name)
            
            try:
                for term in search_terms:
                    if period_records >= records_per_period or total_records >= max_records:
                        break
                    
                    try:
                        # Use 'new' sort to get chronological data
                        for post in subreddit.search(term, limit=None, sort="new"):
                            if period_records >= records_per_period or total_records >= max_records:
                                break
                            
                            post_date = datetime.datetime.fromtimestamp(post.created_utc)
                            
                            # Check if post is in this time period
                            if start_date <= post_date <= end_date:
                                remaining = min(
                                    records_per_period - period_records,
                                    max_records - total_records
                                ) - 1
                                
                                post_data = extract_all_data(post, subreddit_name, term, max_comments=remaining)
                                if post_data:
                                    all_data.append(post_data)
                                    records_added = 1 + len(post_data['comments'])
                                    total_records += records_added
                                    period_records += records_added
                                    print(f"    {post_date.year}: {post.title[:40]}... ({len(post_data['comments'])} comments) [Period: {period_records}/{records_per_period}] [Total: {total_records:,}/{max_records:,}]")
                        
                        time.sleep(1)
                    except Exception as e:
                        print(f"    Error: {e}")
                        continue
                        
            except Exception as e:
                print(f"  Error: {e}")
                continue
        
        print(f"  ✓ {start_date.year}-{end_date.year}: Collected {period_records} records")
    
    print(f"\n✓ Collection complete! Total: {total_records:,}")
    return all_data

def extract_all_data(post, subreddit_name, search_term, max_comments=None):
    """Extract data from Olympics posts"""
    
    try:
        post.comments.replace_more(limit=0)  # Faster: don't load nested comments
        comments_data = []
        
        comment_count = 0
        for comment in post.comments.list()[:50]:  # Limit comments per post for speed
            if max_comments and comment_count >= max_comments:
                break
                
            if hasattr(comment, 'body') and comment.body not in ["[deleted]", "[removed]"]:
                try:
                    comments_data.append({
                        "comment_id": comment.id,
                        "comment_text": comment.body,
                        "comment_score": comment.score,
                        "comment_created": comment.created_utc,
                        "comment_author": str(comment.author) if comment.author else "[deleted]"
                    })
                    comment_count += 1
                except:
                    continue
        
        return {
            "post_id": post.id,
            "subreddit": subreddit_name,
            "search_term": search_term,
            "title": post.title,
            "text": post.selftext,
            "score": post.score,
            "num_comments": post.num_comments,
            "created_utc": post.created_utc,
            "url": post.url,
            "author": str(post.author) if post.author else "[deleted]",
            "comments": comments_data,
            "total_comments_collected": len(comments_data)
        }
        
    except Exception as e:
        return None

def save_to_csv(data, filename="olympics_reddit_data_60k.csv"):
    """Save data with proper CSV formatting"""
    
    if not data:
        print("No data to save!")
        return None
    
    with open(filename, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file, quoting=csv.QUOTE_ALL)
        
        writer.writerow([
            "id", "date", "author", "title", "text", "comment_on", 
            "type", "score", "upvote_ratio", "url", "permalink", 
            "user_flair", "submission_flair"
        ])
        
        record_count = 0
        
        for item in data:
            post_date = datetime.datetime.fromtimestamp(item["created_utc"]).strftime('%m/%d/%Y')
            
            # Clean text
            post_text = str(item["text"]).replace('\n', ' ').replace('\r', ' ')
            post_title = str(item["title"]).replace('\n', ' ').replace('\r', ' ')
            
            writer.writerow([
                item["post_id"], post_date, item["author"],
                post_title, post_text, "",
                "Submission", item["score"], "",
                item["url"],
                f"https://www.reddit.com/r/{item['subreddit']}/comments/{item['post_id']}/",
                "None", "None"
            ])
            record_count += 1
            
            for comment in item["comments"]:
                comment_date = datetime.datetime.fromtimestamp(comment["comment_created"]).strftime('%m/%d/%Y')
                comment_text = str(comment["comment_text"]).replace('\n', ' ').replace('\r', ' ')
                
                writer.writerow([
                    comment["comment_id"], comment_date, comment["comment_author"],
                    "", comment_text, item["post_id"],
                    "Comment", comment["comment_score"], "", "",
                    f"https://www.reddit.com/r/{item['subreddit']}/comments/{item['post_id']}/_/{comment['comment_id']}/",
                    "None", "None"
                ])
                record_count += 1
    
    print(f"\n✓ Saved {record_count:,} records to {filename}")
    return filename

if __name__ == "__main__":
    print("Starting Olympics data collection...")
    print("Target: 60,000 records distributed across 2012-2025\n")
    
    data = collect_paralympics_data(max_records=60000)
    
    if data:
        csv_file = save_to_csv(data)
        print(f"\n✓ Completed! File: {csv_file}")
        print(f"✓ Total posts: {len(data):,}")
    else:
        print("No data collected.")




import praw
from dotenv import load_dotenv
import os
import csv
import time
import datetime

# Load environment variables from .env file
load_dotenv()

reddit = praw.Reddit(
    client_id=os.getenv('REDDIT_CLIENT_ID'),
    client_secret=os.getenv('REDDIT_CLIENT_SECRET'),
    user_agent="script:ParalympicsData:1.0 (by /u/thugged_life)"
)

def is_within_timeframe(created_utc):
    """Check if post/comment is from 2012-2025"""
    post_date = datetime.datetime.fromtimestamp(created_utc)
    return 2012 <= post_date.year <= 2025

def collect_paralympics_data(max_records=100000):
    """Collect Olympics data up to max_records limit"""

    # Search terms for Olympics content
    search_terms = [
        "Olympics",
        "Olympic athlete", 
        "Olympic games",
        "Summer Olympics",
        "Winter Olympics",
        "Olympic champion",
        "Olympic medal",

        # Summer Olympics by location with years (2012-2024)
        "London Olympics", "London 2012",
        "Rio Olympics", "Rio 2016",
        "Tokyo Olympics", "Tokyo 2020", "Tokyo 2021",
        "Paris Olympics", "Paris 2024",
        
        # Winter Olympics by location (2014-2026)
        "Sochi Olympics", "Sochi 2014",
        "Sochi Winter Olympics",
        "PyeongChang Olympics", "PyeongChang 2018",
        "PyeongChang Winter Olympics",
        "Beijing Olympics", "Beijing 2022",
        "Beijing Winter Olympics",
    ]
    
    subreddits = [
        "olympics", "sports", "swimming", "trackandfield",
        "unpopularopinion", "changemyview", "askreddit",
        "news", "worldnews"
    ]

    all_data = []
    total_records = 0
    
    for subreddit_name in subreddits:
        if total_records >= max_records:
            print(f"\n✓ Reached target of {max_records} records!")
            break
            
        print(f"Searching in r/{subreddit_name}...")
        subreddit = reddit.subreddit(subreddit_name)
        
        try:
            for term in search_terms:
                if total_records >= max_records:
                    break
                    
                print(f"  Searching for '{term}'...")
                try:
                    for post in subreddit.search(term, limit=None, sort="relevance"):
                        if total_records >= max_records:
                            print(f"  ✓ Reached {max_records} limit, stopping...")
                            break
                            
                        if is_within_timeframe(post.created_utc):
                            # Calculate how many comments we can still collect
                            remaining = max_records - total_records - 1  # -1 for the post itself
                            
                            post_data = extract_all_data(post, subreddit_name, term, max_comments=remaining)
                            if post_data:
                                all_data.append(post_data)
                                records_added = 1 + len(post_data['comments'])
                                total_records += records_added
                                print(f"    Collected post: {post.title[:50]}... ({len(post_data['comments'])} comments) [Total: {total_records}/{max_records}]")
                                
                                # Stop if we've reached the limit
                                if total_records >= max_records:
                                    break

                    time.sleep(1)
                except Exception as e:
                    print(f"  Error searching '{term}': {e}")
                    continue
                    
        except Exception as e:
            print(f"Error accessing r/{subreddit_name}: {e}")
            continue
    
    print(f"\n✓ Collection complete! Total records: {total_records}")
    return all_data

def extract_all_data(post, subreddit_name, search_term, max_comments=None):
    """Extract data from Olympics posts with optional comment limit"""
    
    try:
        print(f"      Loading comments for post {post.id}...")
        post.comments.replace_more(limit=None)
        comments_data = []
        
        comment_count = 0
        for comment in post.comments.list():
            if max_comments and comment_count >= max_comments:
                break
                
            if hasattr(comment, 'body') and comment.body not in ["[deleted]", "[removed]"]:
                if is_within_timeframe(comment.created_utc):
                    comments_data.append({
                        "comment_id": comment.id,
                        "comment_text": comment.body,
                        "comment_score": comment.score,
                        "comment_created": comment.created_utc,
                        "comment_author": str(comment.author) if comment.author else "[deleted]"
                    })
                    comment_count += 1
        
        return {
            "post_id": post.id,
            "subreddit": subreddit_name,
            "search_term": search_term,
            "title": post.title,
            "text": post.selftext,
            "score": post.score,
            "num_comments": post.num_comments,
            "created_utc": post.created_utc,
            "url": post.url,
            "author": str(post.author) if post.author else "[deleted]",
            "comments": comments_data,
            "total_comments_collected": len(comments_data)
        }
        
    except Exception as e:
        print(f"Error processing post {post.id}: {e}")
        return None

def save_to_csv(data, filename="olympics_reddit_data_31k.csv"):
    """Save data in Reddit's standard format"""
    
    if not data:
        print("No data to save!")
        return None
    
    with open(filename, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        
        writer.writerow([
            "id", "date", "author", "title", "text", "comment_on", 
            "type", "score", "upvote_ratio", "url", "permalink", 
            "user_flair", "submission_flair"
        ])
        
        record_count = 0
        
        for item in data:
            # Write the post
            post_date = datetime.datetime.fromtimestamp(item["created_utc"]).strftime('%m/%d/%Y')
            
            writer.writerow([
                item["post_id"],
                post_date,
                item["author"],
                item["title"],
                item["text"],
                "",
                "Submission",
                item["score"],
                "",
                item["url"],
                f"https://www.reddit.com/r/{item['subreddit']}/comments/{item['post_id']}/",
                "None",
                "None"
            ])
            record_count += 1
            
            # Write comments
            for comment in item["comments"]:
                comment_date = datetime.datetime.fromtimestamp(comment["comment_created"]).strftime('%m/%d/%Y')
                
                writer.writerow([
                    comment["comment_id"],
                    comment_date,
                    comment["comment_author"],
                    "",
                    comment["comment_text"],
                    item["post_id"],
                    "Comment",
                    comment["comment_score"],
                    "",
                    "",
                    f"https://www.reddit.com/r/{item['subreddit']}/comments/{item['post_id']}/_/{comment['comment_id']}/",
                    "None",
                    "None"
                ])
                record_count += 1
    
    print(f"\n✓ Saved {record_count} total records to {filename}")
    return filename

# Run the data collection
if __name__ == "__main__":
    print("Starting Olympics data collection...")
    print("Target: 100,000 records (posts + comments)\n")
    
    data = collect_paralympics_data(max_records=100000)
    
    if data:
        csv_file = save_to_csv(data)
        print(f"\n✓ Data collection completed!")
        print(f"✓ File ready: {csv_file}")
        print(f"✓ Total posts collected: {len(data)}")
        
    else:
        print("No data collected.")



import praw
from dotenv import load_dotenv
import os
import csv
import time
import datetime

# Load environment variables from .env file
load_dotenv()

reddit = praw.Reddit(
    client_id=os.getenv('REDDIT_CLIENT_ID'),
    client_secret=os.getenv('REDDIT_CLIENT_SECRET'),
    user_agent="script:ParalympicsData:1.0 (by /u/thugged_life)"
)

def is_within_timeframe(created_utc):
    """Check if post/comment is from 2012-2025"""
    post_date = datetime.datetime.fromtimestamp(created_utc)
    return 2012 <= post_date.year <= 2025

def collect_paralympics_data():
    """Collect ALL Paralympics content - no limit"""

     # Search terms for Olympics content
    search_terms = [
        "Olympics",
        "Olympic athlete", 
        "Olympic games",
        "Summer Olympics",
        "Winter Olympics",
        "Olympic champion",
        "Olympic medal",

        # Summer Olympics by location with years (2012-2024)
        "London Olympics", "London 2012",
        "Rio Olympics", "Rio 2016",
        "Tokyo Olympics", "Tokyo 2020", "Tokyo 2021",
        "Paris Olympics", "Paris 2024",
        
        # Winter Olympics by location (2014-2026)
        "Sochi Olympics", "Sochi 2014",
        "Sochi Winter Olympics",
        "PyeongChang Olympics", "PyeongChang 2018",
        "PyeongChang Winter Olympics",
        "Beijing Olympics", "Beijing 2022",
        "Beijing Winter Olympics",


    ]
    
    # Same subreddits as Paralympics for fair comparison
    subreddits = [
        "olympics", "sports", "swimming", "trackandfield",
        "unpopularopinion", "changemyview", "askreddit",
        "news", "worldnews"
    ]

    all_data = []
    total_records = 0
    
    for subreddit_name in subreddits:
        print(f"Searching in r/{subreddit_name}...")
        subreddit = reddit.subreddit(subreddit_name)
        
        try:
            # Search for Paralympics content
            for term in search_terms:
                print(f"  Searching for '{term}'...")
                try:
                    for post in subreddit.search(term, limit=100, sort="relevance"):
                        if is_within_timeframe(post.created_utc):
                            post_data = extract_all_data(post, subreddit_name, term)
                            if post_data:
                                all_data.append(post_data)
                                # Count post + comments collected
                                records_added = 1 + len(post_data['comments'])
                                total_records += records_added
                                print(f"    Collected post: {post.title[:50]}... ({len(post_data['comments'])} comments) [Total: {total_records}]")

                    time.sleep(1)  # Rate limiting
                except Exception as e:
                    print(f"  Error searching '{term}': {e}")
                    continue
                    
        except Exception as e:
            print(f"Error accessing r/{subreddit_name}: {e}")
            continue
    
    print(f"\n✓ Collection complete! Total records: {total_records}")
    return all_data

def extract_all_data(post, subreddit_name, search_term):
    """Extract ALL data from Paralympics posts"""
    
    try:
        # Get ALL comments
        print(f"      Loading comments for post {post.id}...")
        post.comments.replace_more(limit=None)  # Get ALL comments
        comments_data = []
        
        for comment in post.comments.list():
            if hasattr(comment, 'body') and comment.body not in ["[deleted]", "[removed]"]:
                if is_within_timeframe(comment.created_utc):
                    comments_data.append({
                        "comment_id": comment.id,
                        "comment_text": comment.body,
                        "comment_score": comment.score,
                        "comment_created": comment.created_utc,
                        "comment_author": str(comment.author) if comment.author else "[deleted]"
                    })
        
        return {
            "post_id": post.id,
            "subreddit": subreddit_name,
            "search_term": search_term,
            "title": post.title,
            "text": post.selftext,
            "score": post.score,
            "num_comments": post.num_comments,
            "created_utc": post.created_utc,
            "url": post.url,
            "author": str(post.author) if post.author else "[deleted]",
            "comments": comments_data,
            "total_comments_collected": len(comments_data)
        }
        
    except Exception as e:
        print(f"Error processing post {post.id}: {e}")
        return None

def save_to_csv(data, filename="olympics_reddit_data_full.csv"):
    """Save ALL data in Reddit's standard format - all posts and comments in one CSV"""
    
    if not data:
        print("No data to save!")
        return None
    
    with open(filename, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        
        # Header matching Reddit's format
        writer.writerow([
            "id", "date", "author", "title", "text", "comment_on", 
            "type", "score", "upvote_ratio", "url", "permalink", 
            "user_flair", "submission_flair"
        ])
        
        record_count = 0
        
        for item in data:
            # Write the submission/post
            post_date = datetime.datetime.fromtimestamp(item["created_utc"]).strftime('%m/%d/%Y')
            
            writer.writerow([
                item["post_id"],                    # id
                post_date,                          # date
                item["author"],                     # author
                item["title"],                      # title
                item["text"],                       # text (selftext)
                "",                                 # comment_on (empty for submissions)
                "Submission",                       # type
                item["score"],                      # score
                "",                                 # upvote_ratio
                item["url"],                        # url
                f"https://www.reddit.com/r/{item['subreddit']}/comments/{item['post_id']}/",  # permalink
                "None",                             # user_flair
                "None"                              # submission_flair
            ])
            record_count += 1
            
            # Write ALL comments for this post
            for comment in item["comments"]:
                comment_date = datetime.datetime.fromtimestamp(comment["comment_created"]).strftime('%m/%d/%Y')
                
                writer.writerow([
                    comment["comment_id"],          # id
                    comment_date,                   # date
                    comment["comment_author"],      # author
                    "",                             # title (empty for comments)
                    comment["comment_text"],        # text
                    item["post_id"],               # comment_on (parent post ID)
                    "Comment",                      # type
                    comment["comment_score"],       # score
                    "",                             # upvote_ratio (empty for comments)
                    "",                             # url (empty for comments)
                    f"https://www.reddit.com/r/{item['subreddit']}/comments/{item['post_id']}/_/{comment['comment_id']}/",  # permalink
                    "None",                         # user_flair
                    "None"                          # submission_flair
                ])
                record_count += 1
    
    print(f"\n✓ Saved {record_count} total records to {filename}")
    print(f"  Format: Reddit-compatible CSV with posts and comments combined")
    
    return filename

# Run the data collection
if __name__ == "__main__":
    print("Starting Paralympics data collection...")
    print("Collecting ALL Paralympics data (no limit) in Reddit format.\n")
    
    data = collect_paralympics_data()
    
    if data:
        csv_file = save_to_csv(data)
        print(f"\n✓ Data collection completed!")
        print(f"✓ File ready: {csv_file}")
        print(f"✓ Total posts collected: {len(data)}")
        print("  You can now use this CSV with other Reddit analysis tools.")
        
    else:
        print("No data collected.")