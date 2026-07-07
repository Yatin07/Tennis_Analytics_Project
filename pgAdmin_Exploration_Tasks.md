# 🐘 pgAdmin Exploration Tasks

Welcome to pgAdmin! Now that you have successfully imported your tennis data into PostgreSQL, it is time to explore the interface and learn how to interact with your data. 

Treat this file as a checklist. Try to complete each task to become familiar with how database management works.

## Task 1: Navigation & Viewing Data (No Code Required)
*pgAdmin has a built-in spreadsheet-like viewer. Let's find your data.*
- [ ] In the left sidebar, expand the tree: `Servers` -> `PostgreSQL` -> `Databases` -> `tennis_db` -> `Schemas` -> `public` -> `Tables`.
- [ ] Right-click on the `players` table.
- [ ] Select **View/Edit Data** -> **First 100 Rows**.
- [ ] Explore the window that opens on the right. Notice how it looks exactly like an Excel file.
- [ ] Repeat the same process to view the first 100 rows of the `matches` table.

## Task 2: GUI Filtering & Sorting
*You can search for specific data without writing SQL code.*
- [ ] While viewing the `players` table, click the **Filter/Sort** icon (it looks like a funnel in the toolbar above the data grid).
- [ ] Add a filter to find a specific player (e.g., `name_first` = 'Roger' or `ioc` = 'SUI').
- [ ] Click the header of any column to sort the table alphabetically/numerically.

## Task 3: The Query Tool (Writing your first SQL)
*This is where the real power of databases lies. We will write commands directly to the database engine.*
- [ ] Right-click on the `tennis_db` database (or any table) in the left sidebar.
- [ ] Select **Query Tool**. A blank text editor will open.
- [ ] Type the following SQL command to count how many total players you have:
  ```sql
  SELECT COUNT(*) FROM players;
  ```
- [ ] Click the **Execute** button (it looks like a Play button ▶️ or press `F5`). Check the "Data Output" tab at the bottom to see the total number!

## Task 4: Practice SQL Queries
*Clear the previous query and try running these one by one in the Query Tool to see what they do:*

- [ ] **Find a specific player by last name:**
  ```sql
  SELECT * FROM players WHERE name_last = 'Federer';
  ```
- [ ] **Find the 10 tallest players (Sorting and Limiting):**
  ```sql
  SELECT name_first, name_last, height FROM players ORDER BY height DESC LIMIT 10;
  ```
- [ ] **Explore Matches (Filtering):**
  ```sql
  SELECT tourney_name, surface, score FROM matches WHERE surface = 'Grass' LIMIT 20;
  ```

## Task 5: Inspecting the Schema & Rules
*Let's see how our Python script actually created the rules (Constraints) in the database.*
- [ ] In the left sidebar, expand `Tables` -> `players`.
- [ ] Expand **Columns**. Notice how every column has a data type (e.g., `text` or `character varying`).
- [ ] Expand **Constraints**. You should see the Primary Key constraint we added via Python. 
- [ ] Check the `matches` table constraints. You should see the Foreign Keys (`fk_winner`, `fk_loser`) that guarantee the match winners actually exist in the players table!

---
**Next Steps:** Once you feel comfortable navigating pgAdmin, viewing data, and running simple `SELECT` queries, you have mastered the basics of interacting with a live database!
