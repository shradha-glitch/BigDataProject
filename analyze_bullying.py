import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from scipy import stats

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Load the dataset
print("Loading dataset...")
df = pd.read_csv('Reddit_Paralympics_Perspective_Api.csv')

# Convert date to datetime
df['date'] = pd.to_datetime(df['date'])
df['year'] = df['date'].dt.year
df['year_month'] = df['date'].dt.to_period('M')

# List of toxicity columns
toxicity_cols = [
    'Toxicity', 'Severe Toxicity', 'Identity Attack', 'Insult', 'Profanity', 'Threat'
]

print(f"Total records: {len(df)}")
print(f"Date range: {df['date'].min()} to {df['date'].max()}")
print()

# ============================================================================
# 1. CORRELATION ANALYSIS
# ============================================================================
print("="*70)
print("1. CORRELATION ANALYSIS BETWEEN TOXICITY METRICS")
print("="*70)

# Calculate correlation matrix
corr_matrix = df[toxicity_cols].corr()

print("\nCorrelation Matrix:")
print(corr_matrix.round(3))

# Find strongest correlations
print("\nStrongest Correlations (excluding diagonal):")
correlations = []
for i in range(len(toxicity_cols)):
    for j in range(i+1, len(toxicity_cols)):
        correlations.append({
            'Metric 1': toxicity_cols[i],
            'Metric 2': toxicity_cols[j],
            'Correlation': corr_matrix.iloc[i, j]
        })

correlations_df = pd.DataFrame(correlations).sort_values('Correlation', ascending=False)
print(correlations_df.head(10).to_string(index=False))

# Visualize correlation matrix
plt.figure(figsize=(10, 8))
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, 
            square=True, linewidths=1, cbar_kws={"shrink": 0.8})
plt.title('Correlation Matrix of Toxicity Metrics', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('olympics_toxicity_correlation_matrix.png', dpi=300)
print("\n✓ Saved: olympics_toxicity_correlation_matrix.png")
plt.show()


# Add this after the correlation analysis section (after line 64)

# ============================================================================
# TOTAL COMMENTS PER TOXICITY CATEGORY
# ============================================================================
print("\n" + "="*70)
print("TOTAL COMMENTS IN EACH TOXICITY CATEGORY")
print("="*70)

# Define thresholds
thresholds = {
    'Low (< 0.3)': (0, 0.3),
    'Medium (0.3-0.7)': (0.3, 0.7),
    'High (>= 0.7)': (0.7, 1.0)
}

category_counts = {}

for col in toxicity_cols:
    print(f"\n{col}:")
    counts = {}
    
    for threshold_name, (low, high) in thresholds.items():
        if high == 1.0:
            count = (df[col] >= low).sum()
        else:
            count = ((df[col] >= low) & (df[col] < high)).sum()
        
        counts[threshold_name] = count
        percentage = (count / len(df)) * 100
        print(f"  {threshold_name:20s}: {count:6d} comments ({percentage:5.2f}%)")
    
    category_counts[col] = counts

# Create a summary DataFrame
summary_counts_df = pd.DataFrame(category_counts).T
summary_counts_df['Total'] = len(df)
print("\n" + "="*70)
print("SUMMARY TABLE:")
print("="*70)
print(summary_counts_df)

# Save to CSV
summary_counts_df.to_csv('olympics_toxicity_category_counts.csv')
print("\n✓ Saved: olympics_toxicity_category_counts.csv")

# Visualization: Stacked bar chart
fig, ax = plt.subplots(figsize=(12, 7))

categories = list(category_counts.keys())
low_counts = [category_counts[cat]['Low (< 0.3)'] for cat in categories]
medium_counts = [category_counts[cat]['Medium (0.3-0.7)'] for cat in categories]
high_counts = [category_counts[cat]['High (>= 0.7)'] for cat in categories]

x = np.arange(len(categories))
width = 0.6

bars1 = ax.bar(x, low_counts, width, label='Low (< 0.3)', color='#2ecc71')
bars2 = ax.bar(x, medium_counts, width, bottom=low_counts, label='Medium (0.3-0.7)', color='#f39c12')
bars3 = ax.bar(x, high_counts, width, bottom=np.array(low_counts)+np.array(medium_counts), 
               label='High (>= 0.7)', color='#e74c3c')

ax.set_xlabel('Toxicity Category', fontsize=12)
ax.set_ylabel('Number of Comments', fontsize=12)
ax.set_title('Distribution of Comments Across Toxicity Levels', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(categories, rotation=30, ha='right')
ax.legend()
ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('olympics_toxicity_category_distribution.png', dpi=300)
print("✓ Saved: olympics_toxicity_category_distribution.png")
plt.show()

# Percentage visualization
fig, ax = plt.subplots(figsize=(12, 7))

low_pcts = [(category_counts[cat]['Low (< 0.3)']/len(df))*100 for cat in categories]
medium_pcts = [(category_counts[cat]['Medium (0.3-0.7)']/len(df))*100 for cat in categories]
high_pcts = [(category_counts[cat]['High (>= 0.7)']/len(df))*100 for cat in categories]

bars1 = ax.bar(x, low_pcts, width, label='Low (< 0.3)', color='#2ecc71')
bars2 = ax.bar(x, medium_pcts, width, bottom=low_pcts, label='Medium (0.3-0.7)', color='#f39c12')
bars3 = ax.bar(x, high_pcts, width, bottom=np.array(low_pcts)+np.array(medium_pcts), 
               label='High (>= 0.7)', color='#e74c3c')

ax.set_xlabel('Toxicity Category', fontsize=12)
ax.set_ylabel('Percentage (%)', fontsize=12)
ax.set_title('Percentage Distribution of Comments Across Toxicity Levels', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(categories, rotation=30, ha='right')
ax.legend()
ax.grid(axis='y', alpha=0.3)
ax.set_ylim(0, 100)

plt.tight_layout()
plt.savefig('olympics_toxicity_category_percentages.png', dpi=300)
print("✓ Saved: olympics_toxicity_category_percentages.png")
plt.show()

# Print summary statistics
print("\n" + "="*70)
print("SUMMARY STATISTICS BY SEVERITY LEVEL:")
print("="*70)

for threshold_name, (low, high) in thresholds.items():
    print(f"\n{threshold_name}:")
    for col in toxicity_cols:
        if high == 1.0:
            count = (df[col] >= low).sum()
        else:
            count = ((df[col] >= low) & (df[col] < high)).sum()
        percentage = (count / len(df)) * 100
        print(f"  {col:20s}: {count:6d} ({percentage:5.2f}%)")



# ============================================================================
# 2. IDENTIFY MOST TOXIC COMMENTS
# ============================================================================
print("\n" + "="*70)
print("2. MOST TOXIC COMMENTS FOR QUALITATIVE ANALYSIS")
print("="*70)

# Create overall toxicity score (average of all metrics)
df['Overall_Toxicity'] = df[toxicity_cols].mean(axis=1)

# Top 10 most toxic comments overall
print("\nTop 10 Most Toxic Comments (by overall score):")
top_toxic = df.nlargest(10, 'Overall_Toxicity')[
    ['date', 'text', 'Overall_Toxicity'] + toxicity_cols
]

for idx, row in top_toxic.iterrows():
    print(f"\n{'-'*70}")
    print(f"Date: {row['date']}")
    print(f"Overall Toxicity: {row['Overall_Toxicity']:.4f}")
    print(f"Text: {row['text'][:200]}...")
    print(f"Scores - Toxicity: {row['Toxicity']:.3f}, Severe: {row['Severe Toxicity']:.3f}, "
          f"Insult: {row['Insult']:.3f}, Profanity: {row['Profanity']:.3f}")

# Top comment for each category
print("\n" + "="*70)
print("HIGHEST SCORING COMMENT PER CATEGORY:")
print("="*70)

for col in toxicity_cols:
    max_row = df.loc[df[col].idxmax()]
    print(f"\n{col} (Score: {max_row[col]:.4f}):")
    print(f"Date: {max_row['date']}")
    print(f"Text: {max_row['text'][:200]}...")

# Save top toxic comments to CSV for detailed analysis
top_toxic_export = df.nlargest(50, 'Overall_Toxicity')[
    ['id', 'date', 'author', 'text', 'Overall_Toxicity'] + toxicity_cols
]
top_toxic_export.to_csv('olympics_top_50_toxic_comments.csv', index=False)
print("\n✓ Saved top 50 toxic comments to: olympics_top_50_toxic_comments.csv")

# ============================================================================
# 3. DISTRIBUTION VISUALIZATIONS
# ============================================================================
print("\n" + "="*70)
print("3. CREATING DISTRIBUTION VISUALIZATIONS")
print("="*70)

# Distribution histograms
fig, axes = plt.subplots(2, 3, figsize=(16, 10))
axes = axes.flatten()

for idx, col in enumerate(toxicity_cols):
    ax = axes[idx]
    
    # Histogram with KDE
    ax.hist(df[col], bins=50, alpha=0.7, color='skyblue', edgecolor='black')
    ax.axvline(df[col].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {df[col].mean():.3f}')
    ax.axvline(df[col].median(), color='green', linestyle='--', linewidth=2, label=f'Median: {df[col].median():.3f}')
    
    ax.set_xlabel('Score')
    ax.set_ylabel('Frequency')
    ax.set_title(f'{col} Distribution')
    ax.legend()
    ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('olympics_toxicity_distributions.png', dpi=300)
print("✓ Saved: olympics_toxicity_distributions.png")
plt.show()

# Box plots
plt.figure(figsize=(12, 6))
df_melted = df[toxicity_cols].melt(var_name='Category', value_name='Score')
sns.boxplot(data=df_melted, x='Category', y='Score', palette='Set2')
plt.xticks(rotation=30)
plt.title('Distribution of Toxicity Scores by Category', fontsize=14, fontweight='bold')
plt.ylabel('Score')
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('olympics_toxicity_boxplots.png', dpi=300)
print("✓ Saved: olympics_toxicity_boxplots.png")
plt.show()

# ============================================================================
# 4. TEMPORAL ANALYSIS
# ============================================================================
print("\n" + "="*70)
print("4. TEMPORAL ANALYSIS - TOXICITY OVER TIME")
print("="*70)

# Monthly averages for all toxicity types
monthly_toxicity = df.groupby('year_month')[toxicity_cols].mean()

plt.figure(figsize=(14, 8))
for col in toxicity_cols:
    plt.plot(monthly_toxicity.index.astype(str), monthly_toxicity[col], marker='o', label=col, linewidth=2)

plt.xlabel('Date (Year-Month)', fontsize=12)
plt.ylabel('Average Toxicity Score', fontsize=12)
plt.title('Average Toxicity Scores Over Time (Monthly)', fontsize=14, fontweight='bold')
plt.legend(loc='upper left')
plt.xticks(rotation=45, ha='right')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('olympics_toxicity_temporal_monthly.png', dpi=300)
print("✓ Saved: olympics_toxicity_temporal_monthly.png")
plt.show()

# Yearly averages
yearly_toxicity = df.groupby('year')[toxicity_cols].mean()

plt.figure(figsize=(12, 6))
yearly_toxicity.plot(kind='bar', ax=plt.gca(), width=0.8)
plt.xlabel('Year', fontsize=12)
plt.ylabel('Average Toxicity Score', fontsize=12)
plt.title('Average Toxicity Scores by Year', fontsize=14, fontweight='bold')
plt.legend(title='Category', bbox_to_anchor=(1.05, 1), loc='upper left')
plt.xticks(rotation=0)
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('olympics_toxicity_temporal_yearly.png', dpi=300)
print("✓ Saved: olympics_toxicity_temporal_yearly.png")
plt.show()

# Identify peak toxicity periods
print("\nPeak Toxicity Months (Top 10):")
peak_months = df.groupby('year_month')['Overall_Toxicity'].mean().nlargest(10)
for period, score in peak_months.items():
    print(f"  {period}: {score:.4f}")

# ============================================================================
# 5. TEXT PATTERN ANALYSIS
# ============================================================================
print("\n" + "="*70)
print("5. TEXT PATTERN ANALYSIS")
print("="*70)

# High toxicity threshold
high_toxicity_threshold = 0.7

# Analyze text length vs toxicity
df['text_length'] = df['text'].str.len()

print("\nText Length Statistics:")
print(f"Average text length: {df['text_length'].mean():.1f} characters")
print(f"Average text length (high toxicity): {df[df['Toxicity'] >= high_toxicity_threshold]['text_length'].mean():.1f} characters")
print(f"Average text length (low toxicity): {df[df['Toxicity'] < 0.3]['text_length'].mean():.1f} characters")

# Correlation between text length and toxicity
text_toxicity_corr = df['text_length'].corr(df['Toxicity'])
print(f"\nCorrelation between text length and toxicity: {text_toxicity_corr:.4f}")

# Scatter plot: text length vs toxicity
plt.figure(figsize=(10, 6))
plt.scatter(df['text_length'], df['Toxicity'], alpha=0.1, s=10)
plt.xlabel('Text Length (characters)')
plt.ylabel('Toxicity Score')
plt.title('Text Length vs Toxicity Score', fontsize=14, fontweight='bold')
plt.axhline(y=0.7, color='r', linestyle='--', label='High Toxicity Threshold (0.7)')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('olympics_toxicity_text_length.png', dpi=300)
print("✓ Saved: olympics_toxicity_text_length.png")
plt.show()

# Common words in high toxicity comments
from collections import Counter
import re

high_toxic_texts = df[df['Toxicity'] >= high_toxicity_threshold]['text']
all_words = []

for text in high_toxic_texts:
    words = re.findall(r'\b[a-z]+\b', str(text).lower())
    all_words.extend([w for w in words if len(w) > 3])  # Filter short words

# Stop words to exclude
stop_words = {'that', 'this', 'with', 'from', 'have', 'they', 'were', 'been', 
              'their', 'what', 'when', 'about', 'would', 'there', 'which', 'just'}
filtered_words = [w for w in all_words if w not in stop_words]

word_freq = Counter(filtered_words).most_common(20)

print("\nMost Common Words in High Toxicity Comments:")
for word, count in word_freq:
    print(f"  {word}: {count}")

# Word frequency bar chart
words, counts = zip(*word_freq)
plt.figure(figsize=(12, 6))
plt.barh(words, counts, color='coral')
plt.xlabel('Frequency')
plt.title('Top 20 Words in High Toxicity Comments', fontsize=14, fontweight='bold')
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig('olympics_toxicity_common_words.png', dpi=300)
print("✓ Saved: olympics_toxicity_common_words.png")
plt.show()

# ============================================================================
# 6. SUMMARY STATISTICS REPORT
# ============================================================================
print("\n" + "="*70)
print("6. COMPREHENSIVE SUMMARY REPORT")
print("="*70)

summary_report = []
for col in toxicity_cols:
    high_count = (df[col] >= 0.7).sum()
    high_pct = (high_count / len(df)) * 100
    
    summary_report.append({
        'Metric': col,
        'Mean': df[col].mean(),
        'Median': df[col].median(),
        'Std Dev': df[col].std(),
        'Max': df[col].max(),
        'Count >= 0.7': high_count,
        '% >= 0.7': high_pct
    })

summary_df = pd.DataFrame(summary_report)
print("\nSummary Statistics:")
print(summary_df.to_string(index=False))

# Save summary report
summary_df.to_csv('olympics_toxicity_summary_report.csv', index=False)
print("\n✓ Saved: olympics_toxicity_summary_report.csv")

# ============================================================================
# 7. FINAL INSIGHTS
# ============================================================================
print("\n" + "="*70)
print("7. KEY INSIGHTS FOR REPORT")
print("="*70)

print(f"""
1. OVERALL TOXICITY LEVEL:
   - Mean toxicity: {df['Toxicity'].mean():.4f}
   - {(df['Toxicity'] >= 0.7).sum()} comments ({(df['Toxicity'] >= 0.7).sum()/len(df)*100:.2f}%) are highly toxic (>= 0.7)
   
2. MOST COMMON TOXIC BEHAVIOR:
   - {summary_df.loc[summary_df['Mean'].idxmax(), 'Metric']} has highest average score
   - {summary_df.loc[summary_df['Count >= 0.7'].idxmax(), 'Metric']} has most high-toxicity instances
   
3. CORRELATIONS:
   - Strongest correlation: {correlations_df.iloc[0]['Metric 1']} ↔ {correlations_df.iloc[0]['Metric 2']} ({correlations_df.iloc[0]['Correlation']:.3f})
   
4. TEMPORAL PATTERNS:
   - Peak toxicity period: {peak_months.idxmax()} (score: {peak_months.max():.4f})
   - {len(yearly_toxicity)} years of data analyzed
   
5. TEXT PATTERNS:
   - Text length and toxicity correlation: {text_toxicity_corr:.4f}
   - Most common word in toxic comments: "{word_freq[0][0]}" ({word_freq[0][1]} occurrences)
""")

print("\n" + "="*70)
print("✓ ANALYSIS COMPLETE!")
print("="*70)
print("\nGenerated files:")
print("  - olympics_toxicity_correlation_matrix.png")
print("  - olympics_toxicity_distributions.png")
print("  - olympics_toxicity_boxplots.png")
print("  - olympics_toxicity_temporal_monthly.png")
print("  - olympics_toxicity_temporal_yearly.png")
print("  - olympics_toxicity_text_length.png")
print("  - olympics_toxicity_common_words.png")
print("  - olympics_top_50_toxic_comments.csv")
print("  - olympics_toxicity_summary_report.csv")