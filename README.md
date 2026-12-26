# GitLab

A small repository for practising Git.

## Files

- `exp4.txt`: sample text file
- `wordcount.py`: counts the lines, words and characters in a text file
- `test_wordcount.py`: tests for the word counter
- `git-cheatsheet.md`: common Git commands

## Usage

```bash
# Count one file or several
python wordcount.py exp4.txt README.md

# Count text from another command
git log --oneline | python wordcount.py

# Also list the 5 most common words
python wordcount.py --top 5 README.md

# Run the tests
python -m unittest
```
