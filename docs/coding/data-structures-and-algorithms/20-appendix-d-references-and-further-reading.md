# Appendix D: References and further reading


Bibliographic details were checked against publisher, library or official pages on 21 December 2026 where a link is given; the classic papers are cited in their standard published form.

## Textbooks

- Cormen, T. H., Leiserson, C. E., Rivest, R. L. and Stein, C. [*Introduction to Algorithms*, 4th edition](https://mitpressbookstore.mit.edu/book/9780262046305). MIT Press, 2022. The standard comprehensive reference; the source of the general master theorem, the Huffman example in Chapter 13, and full treatments of red-black trees and matroids.
- Skiena, S. S. [*The Algorithm Design Manual*, 3rd edition](https://www.springer.com/978-3-030-54255-9). Springer, 2020. Practical and problem-oriented, with a catalogue of algorithmic problems.
- Goodrich, M. T., Tamassia, R. and Goldwasser, M. H. [*Data Structures and Algorithms in Python*](https://oreilly.com/library/view/data-structures-and/9781118290279). Wiley, 2013. A full textbook treatment in Python, close in spirit to Chapters 2 to 8.
- Dasgupta, S., Papadimitriou, C. H. and Vazirani, U. V. *Algorithms*. McGraw-Hill, 2006. Concise and elegant; the simplified master theorem in Chapter 10 follows its form.
- Kleinberg, J. and Tardos, É. *Algorithm Design*. Addison-Wesley, 2005. The best treatment of greedy proofs, exchange arguments and network flow.
- Sedgewick, R. and Wayne, K. *Algorithms*, 4th edition. Addison-Wesley, 2011. Strong on sorting, searching and implementation detail.
- Knuth, D. E. *The Art of Computer Programming*, Volume 1: *Fundamental Algorithms* (3rd edition, 1997) and Volume 3: *Sorting and Searching* (2nd edition, 1998). Addison-Wesley. The definitive deep reference.
- Roughgarden, T. *Algorithms Illuminated*, Parts 1–4. Soundlikeyourself Publishing, 2017–2020. Clear, lecture-style explanations.
- Bentley, J. *Programming Pearls*, 2nd edition. Addison-Wesley, 2000. Essays on problem solving; the binary search and maximum subarray stories in Chapters 9 and 14.
- Pólya, G. *How to Solve It*. Princeton University Press, 1945. The four-phase method behind Chapter 15.
- McDowell, G. L. *Cracking the Coding Interview*, 6th edition. CareerCup, 2015. The interview process end to end.

## Python documentation

- Python Software Foundation. [TimeComplexity](https://wiki.python.org/moin/TimeComplexity), Python wiki. Costs of operations on CPython’s built-in types.
- Python Software Foundation. [Time complexity of operations on built-in types](https://docs.python.org/3/builtins/time-complexity.html), Python documentation (the page appears in the Python 3.15 documentation). The official version of the same table, used to check Chapter 2 and Appendix B.
- Python Software Foundation. Library reference for the `collections`, `heapq`, `bisect`, `itertools`, `functools`, `graphlib` and `timeit` modules, and the Sorting Techniques HOWTO, in the Python 3 documentation.
- Peters, T. `Objects/listsort.txt` in the CPython source tree: the design notes for Timsort.
- Peters, T. [bpo-34561: Switch to Munro & Wild “powersort” merge strategy](https://mail.python.org/pipermail/python-checkins/2021-September/172195.html), python-checkins, September 2021. The change that shipped in Python 3.11.
- Heimes, C. PEP 456, *Secure and interchangeable hash algorithm*, 2013. The background to hash randomisation in Chapter 5.

## Original papers

- Adelson-Velsky, G. M. and Landis, E. M. An algorithm for the organization of information. *Soviet Mathematics Doklady* 3, 1259–1263, 1962. (AVL trees.)
- Bayer, R. and McCreight, E. Organization and maintenance of large ordered indexes. *Acta Informatica* 1(3), 173–189, 1972. (B-trees.)
- Bellman, R. On a routing problem. *Quarterly of Applied Mathematics* 16(1), 87–90, 1958.
- Bellman, R. *Dynamic Programming*. Princeton University Press, 1957.
- Bentley, J. Programming pearls: algorithm design techniques. *Communications of the ACM* 27(9), 865–873, 1984. (Kadane’s algorithm.)
- Bloch, J. [Extra, Extra – Read All About It: Nearly All Binary Searches and Mergesorts are Broken](https://research.google/blog/extra-extra-read-all-about-it-nearly-all-binary-searches-and-mergesorts-are-broken/). Google Research blog, June 2006.
- Dijkstra, E. W. A note on two problems in connexion with graphs. *Numerische Mathematik* 1, 269–271, 1959.
- Floyd, R. W. Algorithm 97: Shortest path. *Communications of the ACM* 5(6), 345, 1962.
- Floyd, R. W. Algorithm 245: Treesort 3. *Communications of the ACM* 7(12), 701, 1964. (Linear-time heap construction.)
- Ford, L. R. *Network Flow Theory*. RAND Corporation paper P-923, 1956.
- Fredman, M. L. and Tarjan, R. E. Fibonacci heaps and their uses in improved network optimization algorithms. *Journal of the ACM* 34(3), 596–615, 1987.
- Guibas, L. J. and Sedgewick, R. A dichromatic framework for balanced trees. *Proceedings of the 19th Annual Symposium on Foundations of Computer Science*, 8–21, 1978. (Red-black trees.)
- Hart, P. E., Nilsson, N. J. and Raphael, B. A formal basis for the heuristic determination of minimum cost paths. *IEEE Transactions on Systems Science and Cybernetics* 4(2), 100–107, 1968. (A\* search.)
- Held, M. and Karp, R. M. A dynamic programming approach to sequencing problems. *Journal of the Society for Industrial and Applied Mathematics* 10(1), 196–210, 1962.
- Hoare, C. A. R. Quicksort. *The Computer Journal* 5(1), 10–16, 1962.
- Huffman, D. A. A method for the construction of minimum-redundancy codes. *Proceedings of the IRE* 40(9), 1098–1101, 1952.
- Jarník, V. O jistém problému minimálním. *Práce Moravské Přírodovědecké Společnosti* 6, 57–63, 1930.
- Kahn, A. B. Topological sorting of large networks. *Communications of the ACM* 5(11), 558–562, 1962.
- Karatsuba, A. and Ofman, Yu. Multiplication of many-digital numbers by automatic computers. *Doklady Akademii Nauk SSSR* 145, 293–294, 1962.
- Knuth, D. E. Big Omicron and big Omega and big Theta. *SIGACT News* 8(2), 18–24, 1976.
- Kruskal, J. B. On the shortest spanning subtree of a graph and the traveling salesman problem. *Proceedings of the American Mathematical Society* 7(1), 48–50, 1956.
- Levenshtein, V. I. Binary codes capable of correcting deletions, insertions, and reversals. *Soviet Physics Doklady* 10(8), 707–710, 1966.
- Munro, J. I. and Wild, S. Nearly-optimal mergesorts: fast, practical sorting methods that optimally adapt to existing runs. *26th Annual European Symposium on Algorithms (ESA 2018)*, LIPIcs 112, 63:1–63:16, 2018.
- Musser, D. R. Introspective sorting and selection algorithms. *Software: Practice and Experience* 27(8), 983–993, 1997.
- Prim, R. C. Shortest connection networks and some generalizations. *Bell System Technical Journal* 36(6), 1389–1401, 1957.
- Pugh, W. Skip lists: a probabilistic alternative to balanced trees. *Communications of the ACM* 33(6), 668–676, 1990.
- Strassen, V. Gaussian elimination is not optimal. *Numerische Mathematik* 13, 354–356, 1969.
- Tarjan, R. E. Efficiency of a good but not linear set union algorithm. *Journal of the ACM* 22(2), 215–225, 1975.
- Wagner, R. A. and Fischer, M. J. The string-to-string correction problem. *Journal of the ACM* 21(1), 168–173, 1974.
- Warshall, S. A theorem on Boolean matrices. *Journal of the ACM* 9(1), 11–12, 1962.
- Williams, J. W. J. Algorithm 232: Heapsort. *Communications of the ACM* 7(6), 347–348, 1964.

## Practice

Online judges such as LeetCode, Codeforces and Kattis host thousands of problems in the style of this book’s exercises, graded automatically. Pick problems by pattern (Section 15.3) rather than at random, and follow the practice habits in Section 15.7.
