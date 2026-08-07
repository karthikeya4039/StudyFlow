import json
import study_app as sa
from study_app import app

app.testing = True
client = app.test_client()
with client.session_transaction() as sess:
    sess['username'] = 'tester'

original = sa.call_ollama
try:
    sa.call_ollama = lambda prompt, system_prompt=None: json.dumps([
        {
            'question': 'What is Python?',
            'options': ['A snake', 'A programming language', 'A movie', 'A car'],
            'answer': 'A programming language'
        },
        {
            'question': 'Which keyword defines a function in Python?',
            'options': ['func', 'def', 'function', 'lambda'],
            'answer': 'def'
        },
        {
            'question': 'What is the output of 1+1?',
            'options': ['1', '2', '11', 'Error'],
            'answer': '2'
        },
    ])

    resp = client.post('/generate_quiz', data={'topic': 'Python', 'difficulty': 'Easy', 'count': '3'})
    print('generate status:', resp.status_code)
    print('generate headers:', resp.headers)
    with client.session_transaction() as sess:
        print('session quiz exists:', 'quiz' in sess)
        print('session quiz len:', len(sess.get('quiz', [])))
        print('session topic:', sess.get('quiz_topic'))
    print('generate body contains question:', b'What is Python?' in resp.data)
    print('generate body len:', len(resp.data))

    data = {f'q{i+1}': ['A programming language', 'def', '2'][i] for i in range(3)}
    resp2 = client.post('/submit_quiz', data=data)
    print('submit status:', resp2.status_code)
    print('submit headers:', resp2.headers)
    print('submit body snippet:')
    print(resp2.data.decode('utf-8', errors='replace')[:1200])
    print('contains Quiz Completed:', 'Quiz Completed' in resp2.data.decode('utf-8', errors='replace'))
    print('contains quiz_error:', 'quiz_error' in resp2.data.decode('utf-8', errors='replace'))
    print('contains No quiz found', 'No quiz found' in resp2.data.decode('utf-8', errors='replace'))
finally:
    sa.call_ollama = original
