# import csv
# import random
# import re

# def clean_and_sample_data(input_file="olympics_reddit_data_60k.csv", 
#                           output_file="olympics_reddit_data_30k_test.csv",
#                           target_rows=30000):
#     """
#     Comprehensive cleaning and sampling of Olympics data
#     """
    
#     print(f"Reading data from {input_file}...")
    
#     with open(input_file, 'r', encoding='utf-8') as f:
#         reader = csv.DictReader(f)
#         all_rows = list(reader)
    
#     print(f"Total rows in original file: {len(all_rows)}")
    
#     # Clean data
#     cleaned_rows = []
#     removed_counts = {
#         'empty_content': 0,
#         'deleted_removed': 0,
#         'duplicates': 0,
#         'bots': 0,
#         'invalid_date': 0,
#         'no_text': 0
#     }
    
#     seen_ids = set()
    
#     for row in all_rows:
#         # 1. Check for essential fields - ID MUST EXIST
#         if not row.get('id'):
#             removed_counts['empty_content'] += 1
#             continue
        
#         # 2. Remove duplicates - THIS WAS MISSING!
#         if row['id'] in seen_ids:
#             removed_counts['duplicates'] += 1
#             continue
#         seen_ids.add(row['id'])
        
#         # 3. PRIORITIZE TEXT FIELD - Remove [deleted] and [removed] content
#         text_content = row.get('text', '').strip()
#         title_content = row.get('title', '').strip()
        
#         # Clean deleted/removed markers
#         if text_content in ['[deleted]', '[removed]', 'None']:
#             text_content = ''
#         if title_content in ['[deleted]', '[removed]', 'None']:
#             title_content = ''
        
#         # TEXT IS PRIORITY - must have meaningful text content
#         if not text_content or len(text_content) < 10:
#             removed_counts['no_text'] += 1
#             continue
        
#         # 4. More specific bot filtering - only remove clear bots
#         author = row.get('author', '').strip()
        
#         # Only remove if author is clearly a bot or system account
#         bot_keywords = ['automoderator', 'bot]', '_bot', 'bot_', '[deleted]']
#         if (author.lower() in ['[deleted]', 'none', '', 'automoderator'] or 
#             any(keyword in author.lower() for keyword in bot_keywords)):
#             removed_counts['bots'] += 1
#             continue
        
#         # 5. Validate date format
#         if not row.get('date') or row['date'].strip() == '':
#             removed_counts['invalid_date'] += 1
#             continue
        
#         # 6. Clean text content thoroughly
#         # Remove excessive whitespace
#         text_content = re.sub(r'\s+', ' ', text_content).strip()
#         title_content = re.sub(r'\s+', ' ', title_content).strip()
        
#         # Remove markdown artifacts
#         text_content = re.sub(r'\*\*', '', text_content)
#         text_content = re.sub(r'~~', '', text_content)
        
#         # Remove newlines that might break CSV format
#         text_content = text_content.replace('\n', ' ').replace('\r', ' ')
#         title_content = title_content.replace('\n', ' ').replace('\r', ' ')
        
#         # Remove quotes that might break CSV
#         text_content = text_content.replace('"', "'")
#         title_content = title_content.replace('"', "'")
        
#         # 7. Clean all fields
#         cleaned_row = {}
#         for key, value in row.items():
#             if isinstance(value, str):
#                 value = value.strip()
#                 value = re.sub(r'\s+', ' ', value)
#                 # Remove problematic characters
#                 value = value.replace('\n', ' ').replace('\r', ' ').replace('"', "'")
#             cleaned_row[key] = value
        
#         # Update cleaned text
#         cleaned_row['text'] = text_content
#         cleaned_row['title'] = title_content
        
#         # 8. Ensure required fields exist
#         if 'type' not in cleaned_row or cleaned_row['type'] not in ['Submission', 'Comment']:
#             continue
        
#         cleaned_rows.append(cleaned_row)
    
#     print(f"\nCleaning Summary:")
#     print(f"  Original rows: {len(all_rows)}")
#     print(f"  Removed - Empty content: {removed_counts['empty_content']}")
#     print(f"  Removed - No/short text (<10 chars): {removed_counts['no_text']}")
#     print(f"  Removed - Deleted/removed: {removed_counts['deleted_removed']}")
#     print(f"  Removed - Duplicates: {removed_counts['duplicates']}")
#     print(f"  Removed - Bots: {removed_counts['bots']}")
#     print(f"  Removed - Invalid dates: {removed_counts['invalid_date']}")
#     print(f"  ✓ Cleaned rows: {len(cleaned_rows)}")
    
#     # Sample if needed - prioritize longer text
#     if len(cleaned_rows) > target_rows:
#         print(f"\nSampling {target_rows} rows (prioritizing quality text)...")
        
#         # Sort by text length
#         cleaned_rows.sort(key=lambda x: len(x.get('text', '')), reverse=True)
        
#         # Take top 60% by text length + random 40%
#         top_portion = int(target_rows * 0.6)
#         remaining = target_rows - top_portion
        
#         sampled_rows = cleaned_rows[:top_portion]
#         if len(cleaned_rows) > top_portion:
#             sampled_rows += random.sample(cleaned_rows[top_portion:], 
#                                          min(remaining, len(cleaned_rows) - top_portion))
#         random.shuffle(sampled_rows)
#     else:
#         print(f"\nUsing all {len(cleaned_rows)} rows (less than {target_rows})")
#         sampled_rows = cleaned_rows
    
#     # Save to new file - USE QUOTING TO HANDLE SPECIAL CHARACTERS
#     if not sampled_rows:
#         print("\n⚠ ERROR: No rows to save after cleaning!")
#         return
    
#     print(f"\nSaving to {output_file}...")
#     with open(output_file, 'w', newline='', encoding='utf-8') as f:
#         fieldnames = sampled_rows[0].keys()
#         writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_ALL)  # QUOTE ALL FIELDS
        
#         writer.writeheader()
#         writer.writerows(sampled_rows)
    
#     # Statistics
#     posts = sum(1 for row in sampled_rows if row.get('type') == 'Submission')
#     comments = sum(1 for row in sampled_rows if row.get('type') == 'Comment')
    
#     text_lengths = [len(row.get('text', '')) for row in sampled_rows]
#     avg_text = sum(text_lengths) / len(text_lengths)
    
#     print(f"\n✓ Successfully created {output_file}")
#     print(f"✓ Total rows: {len(sampled_rows)}")
#     print(f"✓ Posts: {posts}")
#     print(f"✓ Comments: {comments}")
#     print(f"✓ Post/Comment ratio: {posts/len(sampled_rows)*100:.1f}% / {comments/len(sampled_rows)*100:.1f}%")
#     print(f"\n📝 TEXT QUALITY:")
#     print(f"  Average text length: {avg_text:.0f} characters")
#     print(f"  Min text length: {min(text_lengths)} characters")
#     print(f"  Max text length: {max(text_lengths)} characters")

# if __name__ == "__main__":
#     clean_and_sample_data()











# import csv
# import random
# import re

# def clean_and_sample_data(input_file="olympics_reddit_data_31k.csv", 
#                           output_file="olympics_reddit_data_30k.csv",
#                           target_rows=30000):
#     """
#     Comprehensive cleaning and sampling of Olympics data
#     """
    
#     print(f"Reading data from {input_file}...")
    
#     with open(input_file, 'r', encoding='utf-8') as f:
#         reader = csv.DictReader(f)
#         all_rows = list(reader)
    
#     print(f"Total rows in original file: {len(all_rows)}")
    
#     # Clean data
#     cleaned_rows = []
#     removed_counts = {
#         'empty_content': 0,
#         'deleted_removed': 0,
#         'duplicates': 0,
#         'bots': 0,
#         'invalid_date': 0,
#         'no_text': 0
#     }
    
#     seen_ids = set()
    
#     for row in all_rows:
        
#         # 3. PRIORITIZE TEXT FIELD - Remove [deleted] and [removed] content
#         text_content = row.get('text', '').strip()
#         title_content = row.get('title', '').strip()
        
#         # Clean deleted/removed markers
#         if text_content in ['[deleted]', '[removed]', 'None']:
#             text_content = ''
#         if title_content in ['[deleted]', '[removed]', 'None']:
#             title_content = ''
        
#         # TEXT IS PRIORITY - must have meaningful text content
#         if not text_content or len(text_content) < 10:
#             removed_counts['no_text'] += 1
#             continue
        
#         # 4. FIXED: More specific bot filtering - only remove clear bots
#         author = row.get('author', '').strip()
        
#         # Only remove if author is clearly a bot or system account
#         bot_keywords = ['automoderator', 'bot]', '_bot', 'bot_', '[deleted]']
#         if (author.lower() in ['[deleted]', 'none', '', 'automoderator'] or 
#             any(keyword in author.lower() for keyword in bot_keywords)):
#             removed_counts['bots'] += 1
#             continue
        
#         # 5. Validate date format
#         if not row.get('date') or row['date'].strip() == '':
#             removed_counts['invalid_date'] += 1
#             continue
        
#         # 6. Clean text content thoroughly
#         # Remove excessive whitespace
#         text_content = re.sub(r'\s+', ' ', text_content).strip()
#         title_content = re.sub(r'\s+', ' ', title_content).strip()
        
#         # Remove markdown artifacts
#         text_content = re.sub(r'\*\*', '', text_content)
#         text_content = re.sub(r'~~', '', text_content)
        
#         # 7. Clean all fields
#         cleaned_row = {}
#         for key, value in row.items():
#             if isinstance(value, str):
#                 value = value.strip()
#                 value = re.sub(r'\s+', ' ', value)
#             cleaned_row[key] = value
        
#         # Update cleaned text
#         cleaned_row['text'] = text_content
#         cleaned_row['title'] = title_content
        
#         # 8. Ensure required fields exist
#         if 'type' not in cleaned_row or cleaned_row['type'] not in ['Submission', 'Comment']:
#             continue
        
#         cleaned_rows.append(cleaned_row)
    
#     print(f"\nCleaning Summary:")
#     print(f"  Original rows: {len(all_rows)}")
#     print(f"  Removed - Empty content: {removed_counts['empty_content']}")
#     print(f"  Removed - No/short text (<10 chars): {removed_counts['no_text']}")
#     print(f"  Removed - Deleted/removed: {removed_counts['deleted_removed']}")
#     print(f"  Removed - Duplicates: {removed_counts['duplicates']}")
#     print(f"  Removed - Bots: {removed_counts['bots']}")
#     print(f"  Removed - Invalid dates: {removed_counts['invalid_date']}")
#     print(f"  ✓ Cleaned rows: {len(cleaned_rows)}")
    
#     # Sample if needed - prioritize longer text
#     if len(cleaned_rows) > target_rows:
#         print(f"\nSampling {target_rows} rows (prioritizing quality text)...")
        
#         # Sort by text length
#         cleaned_rows.sort(key=lambda x: len(x.get('text', '')), reverse=True)
        
#         # Take top 60% by text length + random 40%
#         top_portion = int(target_rows * 0.6)
#         remaining = target_rows - top_portion
        
#         sampled_rows = cleaned_rows[:top_portion]
#         if len(cleaned_rows) > top_portion:
#             sampled_rows += random.sample(cleaned_rows[top_portion:], 
#                                          min(remaining, len(cleaned_rows) - top_portion))
#         random.shuffle(sampled_rows)
#     else:
#         print(f"\nUsing all {len(cleaned_rows)} rows (less than {target_rows})")
#         sampled_rows = cleaned_rows
    
#     # Save to new file
#     if not sampled_rows:
#         print("\n⚠ ERROR: No rows to save after cleaning!")
#         return
    
#     print(f"\nSaving to {output_file}...")
#     with open(output_file, 'w', newline='', encoding='utf-8') as f:
#         fieldnames = sampled_rows[0].keys()
#         writer = csv.DictWriter(f, fieldnames=fieldnames)
        
#         writer.writeheader()
#         writer.writerows(sampled_rows)
    
#     # Statistics
#     posts = sum(1 for row in sampled_rows if row.get('type') == 'Submission')
#     comments = sum(1 for row in sampled_rows if row.get('type') == 'Comment')
    
#     text_lengths = [len(row.get('text', '')) for row in sampled_rows]
#     avg_text = sum(text_lengths) / len(text_lengths)
    
#     print(f"\n✓ Successfully created {output_file}")
#     print(f"✓ Total rows: {len(sampled_rows)}")
#     print(f"✓ Posts: {posts}")
#     print(f"✓ Comments: {comments}")
#     print(f"✓ Post/Comment ratio: {posts/len(sampled_rows)*100:.1f}% / {comments/len(sampled_rows)*100:.1f}%")
#     print(f"\n📝 TEXT QUALITY:")
#     print(f"  Average text length: {avg_text:.0f} characters")
#     print(f"  Min text length: {min(text_lengths)} characters")
#     print(f"  Max text length: {max(text_lengths)} characters")

# if __name__ == "__main__":
#     clean_and_sample_data()




import csv
import matplotlib.pyplot as plt
from datetime import datetime
from collections import Counter

def plot_comments_distribution(input_file="olympics_reddit_data_30k_test.csv"):
    """
    Plot the distribution of comments over years 2012-2025
    """
    
    print(f"Reading data from {input_file}...")
    
    # Read data
    with open(input_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        all_rows = list(reader)
    
    print(f"Total rows: {len(all_rows)}")
    
    # Extract years from comments
    comment_years = []
    posts_years = []
    
    for row in all_rows:
        try:
            # Parse date (format: MM/DD/YYYY)
            date_str = row.get('date', '').strip()
            if date_str:
                date_obj = datetime.strptime(date_str, '%m/%d/%Y')
                year = date_obj.year
                
                # Filter for 2012-2025
                if 2012 <= year <= 2025:
                    if row.get('type') == 'Comment':
                        comment_years.append(year)
                    elif row.get('type') == 'Submission':
                        posts_years.append(year)
        except Exception as e:
            continue
    
    print(f"Comments in timeframe: {len(comment_years)}")
    print(f"Posts in timeframe: {len(posts_years)}")
    
    # Count by year
    comment_counts = Counter(comment_years)
    post_counts = Counter(posts_years)
    
    # Create year range
    years = list(range(2012, 2026))
    comment_values = [comment_counts.get(year, 0) for year in years]
    post_values = [post_counts.get(year, 0) for year in years]
    
    # Create plots
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Paralympics Reddit Data Distribution (2012-2025)', fontsize=16, fontweight='bold')
    
    # Plot 1: Comments by Year (Bar)
    axes[0, 0].bar(years, comment_values, color='steelblue', alpha=0.7)
    axes[0, 0].set_title('Comments Distribution by Year', fontsize=12, fontweight='bold')
    axes[0, 0].set_xlabel('Year')
    axes[0, 0].set_ylabel('Number of Comments')
    axes[0, 0].grid(axis='y', alpha=0.3)
    axes[0, 0].set_xticks(years)
    axes[0, 0].tick_params(axis='x', rotation=45)
    
    # Add value labels on bars
    for i, (year, value) in enumerate(zip(years, comment_values)):
        if value > 0:
            axes[0, 0].text(year, value, str(value), ha='center', va='bottom', fontsize=9)
    
    # Plot 2: Posts by Year (Bar)
    axes[0, 1].bar(years, post_values, color='coral', alpha=0.7)
    axes[0, 1].set_title('Posts Distribution by Year', fontsize=12, fontweight='bold')
    axes[0, 1].set_xlabel('Year')
    axes[0, 1].set_ylabel('Number of Posts')
    axes[0, 1].grid(axis='y', alpha=0.3)
    axes[0, 1].set_xticks(years)
    axes[0, 1].tick_params(axis='x', rotation=45)
    
    # Add value labels
    for i, (year, value) in enumerate(zip(years, post_values)):
        if value > 0:
            axes[0, 1].text(year, value, str(value), ha='center', va='bottom', fontsize=9)
    
    # Plot 3: Combined Line Plot
    axes[1, 0].plot(years, comment_values, marker='o', linewidth=2, 
                    color='steelblue', label='Comments', markersize=8)
    axes[1, 0].plot(years, post_values, marker='s', linewidth=2, 
                    color='coral', label='Posts', markersize=8)
    axes[1, 0].set_title('Comments vs Posts Over Time', fontsize=12, fontweight='bold')
    axes[1, 0].set_xlabel('Year')
    axes[1, 0].set_ylabel('Count')
    axes[1, 0].grid(True, alpha=0.3)
    axes[1, 0].legend()
    axes[1, 0].set_xticks(years)
    axes[1, 0].tick_params(axis='x', rotation=45)
    
    # Plot 4: Stacked Area Chart
    axes[1, 1].fill_between(years, 0, comment_values, alpha=0.5, 
                            color='steelblue', label='Comments')
    axes[1, 1].fill_between(years, comment_values, 
                            [c+p for c, p in zip(comment_values, post_values)], 
                            alpha=0.5, color='coral', label='Posts')
    axes[1, 1].set_title('Total Activity Over Time (Stacked)', fontsize=12, fontweight='bold')
    axes[1, 1].set_xlabel('Year')
    axes[1, 1].set_ylabel('Cumulative Count')
    axes[1, 1].grid(True, alpha=0.3)
    axes[1, 1].legend()
    axes[1, 1].set_xticks(years)
    axes[1, 1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    
    # Save plot
    output_file = 'paralympics_distribution_2012_2025.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"\n✓ Plot saved as {output_file}")
    
    # Show plot
    plt.show()
    
    # Print statistics
    print("\n📊 YEAR-BY-YEAR BREAKDOWN:")
    print("Year | Comments | Posts  | Total")
    print("-" * 40)
    for year in years:
        c = comment_counts.get(year, 0)
        p = post_counts.get(year, 0)
        print(f"{year} | {c:8d} | {p:6d} | {c+p:6d}")
    
    print(f"\n📈 SUMMARY:")
    print(f"Total Comments: {len(comment_years)}")
    print(f"Total Posts: {len(posts_years)}")
    print(f"Total Records: {len(comment_years) + len(posts_years)}")
    print(f"Peak Year (Comments): {max(comment_counts, key=comment_counts.get) if comment_counts else 'N/A'}")
    print(f"Peak Year (Posts): {max(post_counts, key=post_counts.get) if post_counts else 'N/A'}")

if __name__ == "__main__":
    # For Olympics data
    plot_comments_distribution("olympics_reddit_data_30k.csv")
    
    # Uncomment below if you also want to plot Olympics data
    # plot_comments_distribution("olympics_reddit_data_31k.csv")