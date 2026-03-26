#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Email MCP Server - Model Context Protocol server for email operations.

This MCP server provides email capabilities to AI agents:
- Send emails via Gmail API
- Create draft emails
- Search and read emails
- Mark emails as read

This is a Silver Tier component for the Personal AI Employee project.

Setup:
1. Install dependencies: pip install mcp google-auth google-api-python-client
2. Set up Gmail API credentials (see Gmail Watcher setup)
3. Run server: python email_mcp_server.py

Usage with Claude Code:
    claude --mcp-server "python email_mcp_server.py"
"""

import sys
import json
import pickle
import logging
import base64
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# MCP SDK
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
except ImportError:
    print("Error: MCP SDK not installed. Run: pip install mcp")
    sys.exit(1)

# Gmail API imports
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError:
    print("Error: Google libraries not installed. Run: pip install google-auth google-api-python-client")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stderr
)
logger = logging.getLogger('email-mcp-server')

# Gmail API scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify'
]


class EmailMCPServer:
    """
    MCP Server for email operations.

    Provides tools for sending, drafting, and managing emails via Gmail API.
    """

    def __init__(self, credentials_dir: str = None):
        """
        Initialize the Email MCP Server.

        Args:
            credentials_dir: Path to OAuth2 credentials directory
        """
        # Set up credentials directory
        if credentials_dir:
            self.credentials_dir = Path(credentials_dir)
        else:
            # Default to user's home directory
            self.credentials_dir = Path.home() / '.ai_employee' / 'credentials'

        self.credentials_dir.mkdir(parents=True, exist_ok=True)

        self.token_path = self.credentials_dir / 'gmail_token.pickle'
        self.credentials_path = self.credentials_dir / 'gmail_credentials.json'

        # Initialize Gmail service
        self.service = None
        self._authenticate()

        # Initialize MCP server
        self.server = Server('email-mcp')

        # Register tools
        self._register_tools()

        logger.info(f'Email MCP Server initialized')
        logger.info(f'Credentials dir: {self.credentials_dir}')

    def _authenticate(self) -> bool:
        """
        Authenticate with Gmail API using OAuth2.

        Returns:
            True if authentication successful
        """
        try:
            creds = None

            # Load existing token if available
            if self.token_path.exists():
                with open(self.token_path, 'rb') as token:
                    creds = pickle.load(token)

            # Refresh or obtain new credentials
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not self.credentials_path.exists():
                        logger.error(
                            f'Credentials file not found: {self.credentials_path}\n'
                            'Please download credentials.json from Google Cloud Console'
                        )
                        return False

                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, SCOPES
                    )
                    creds = flow.run_local_server(port=0, open_browser=False)

                # Save credentials for next run
                with open(self.token_path, 'wb') as token:
                    pickle.dump(creds, token)

            # Build Gmail API service
            self.service = build('gmail', 'v1', credentials=creds)
            logger.info('Gmail API authentication successful')
            return True

        except Exception as e:
            logger.error(f'Authentication failed: {e}')
            return False

    def _register_tools(self):
        """Register MCP tools."""

        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            return [
                Tool(
                    name='email_send',
                    description='Send an email via Gmail API',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'to': {
                                'type': 'string',
                                'description': 'Recipient email address'
                            },
                            'subject': {
                                'type': 'string',
                                'description': 'Email subject line'
                            },
                            'body': {
                                'type': 'string',
                                'description': 'Email body text'
                            },
                            'html': {
                                'type': 'boolean',
                                'description': 'Whether body is HTML (default: false)'
                            },
                            'cc': {
                                'type': 'string',
                                'description': 'CC recipients (comma-separated)'
                            },
                            'bcc': {
                                'type': 'string',
                                'description': 'BCC recipients (comma-separated)'
                            },
                            'attachment_paths': {
                                'type': 'array',
                                'items': {'type': 'string'},
                                'description': 'Paths to files to attach'
                            }
                        },
                        'required': ['to', 'subject', 'body']
                    }
                ),
                Tool(
                    name='email_create_draft',
                    description='Create a draft email (does not send)',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'to': {
                                'type': 'string',
                                'description': 'Recipient email address'
                            },
                            'subject': {
                                'type': 'string',
                                'description': 'Email subject line'
                            },
                            'body': {
                                'type': 'string',
                                'description': 'Email body text'
                            },
                            'html': {
                                'type': 'boolean',
                                'description': 'Whether body is HTML (default: false)'
                            },
                            'cc': {
                                'type': 'string',
                                'description': 'CC recipients (comma-separated)'
                            },
                            'attachment_paths': {
                                'type': 'array',
                                'items': {'type': 'string'},
                                'description': 'Paths to files to attach'
                            }
                        },
                        'required': ['to', 'subject', 'body']
                    }
                ),
                Tool(
                    name='email_search',
                    description='Search for emails in Gmail',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'query': {
                                'type': 'string',
                                'description': 'Gmail search query (e.g., "from:john subject:invoice")'
                            },
                            'max_results': {
                                'type': 'integer',
                                'description': 'Maximum number of results (default: 10)'
                            }
                        },
                        'required': ['query']
                    }
                ),
                Tool(
                    name='email_read',
                    description='Read a specific email by ID',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'email_id': {
                                'type': 'string',
                                'description': 'Gmail message ID'
                            },
                            'include_body': {
                                'type': 'boolean',
                                'description': 'Include full email body (default: true)'
                            }
                        },
                        'required': ['email_id']
                    }
                ),
                Tool(
                    name='email_mark_read',
                    description='Mark an email as read',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'email_id': {
                                'type': 'string',
                                'description': 'Gmail message ID'
                            }
                        },
                        'required': ['email_id']
                    }
                )
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls."""
            try:
                if name == 'email_send':
                    result = await self._send_email(arguments)
                elif name == 'email_create_draft':
                    result = await self._create_draft(arguments)
                elif name == 'email_search':
                    result = await self._search_emails(arguments)
                elif name == 'email_read':
                    result = await self._read_email(arguments)
                elif name == 'email_mark_read':
                    result = await self._mark_as_read(arguments)
                else:
                    return [TextContent(type='text', text=f'Unknown tool: {name}')]

                return [TextContent(type='text', text=json.dumps(result, indent=2))]

            except Exception as e:
                logger.error(f'Tool execution error: {e}')
                return [TextContent(type='text', text=f'Error: {str(e)}')]

    async def _send_email(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send an email.

        Args:
            args: Tool arguments containing to, subject, body, etc.

        Returns:
            Result dictionary
        """
        if not self.service:
            raise Exception('Not authenticated with Gmail')

        to = args.get('to')
        subject = args.get('subject')
        body = args.get('body')
        html = args.get('html', False)
        cc = args.get('cc')
        bcc = args.get('bcc')
        attachment_paths = args.get('attachment_paths', [])

        # Create message
        message = self._create_message(
            to=to,
            subject=subject,
            body=body,
            html=html,
            cc=cc,
            bcc=bcc,
            attachment_paths=attachment_paths
        )

        # Send email
        sent_message = self.service.users().messages().send(
            userId='me',
            body=message
        ).execute()

        logger.info(f'Email sent to {to}, message ID: {sent_message["id"]}')

        return {
            'success': True,
            'message_id': sent_message['id'],
            'thread_id': sent_message.get('threadId', ''),
            'status': 'sent',
            'to': to,
            'subject': subject,
            'timestamp': datetime.now().isoformat()
        }

    async def _create_draft(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a draft email.

        Args:
            args: Tool arguments

        Returns:
            Result dictionary
        """
        if not self.service:
            raise Exception('Not authenticated with Gmail')

        to = args.get('to')
        subject = args.get('subject')
        body = args.get('body')
        html = args.get('html', False)
        cc = args.get('cc')
        attachment_paths = args.get('attachment_paths', [])

        # Create message
        message = self._create_message(
            to=to,
            subject=subject,
            body=body,
            html=html,
            cc=cc,
            attachment_paths=attachment_paths
        )

        # Create draft
        draft = self.service.users().drafts().create(
            userId='me',
            body={'message': message}
        ).execute()

        logger.info(f'Draft created, ID: {draft["id"]}')

        return {
            'success': True,
            'draft_id': draft['id'],
            'message_id': draft['message']['id'],
            'status': 'draft',
            'to': to,
            'subject': subject,
            'timestamp': datetime.now().isoformat()
        }

    async def _search_emails(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Search for emails.

        Args:
            args: Tool arguments containing query and max_results

        Returns:
            Result dictionary with search results
        """
        if not self.service:
            raise Exception('Not authenticated with Gmail')

        query = args.get('query', '')
        max_results = args.get('max_results', 10)

        results = self.service.users().messages().list(
            userId='me',
            q=query,
            maxResults=max_results
        ).execute()

        messages = results.get('messages', [])

        # Get brief info for each message
        email_summaries = []
        for msg in messages:
            message = self.service.users().messages().get(
                userId='me',
                id=msg['id'],
                format='metadata',
                metadataHeaders=['From', 'To', 'Subject', 'Date']
            ).execute()

            headers = {h['name']: h['value'] for h in message['payload']['headers']}
            email_summaries.append({
                'id': msg['id'],
                'thread_id': message.get('threadId', ''),
                'from': headers.get('From', ''),
                'to': headers.get('To', ''),
                'subject': headers.get('Subject', ''),
                'date': headers.get('Date', ''),
                'snippet': message.get('snippet', '')
            })

        return {
            'success': True,
            'count': len(email_summaries),
            'query': query,
            'emails': email_summaries
        }

    async def _read_email(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Read a specific email.

        Args:
            args: Tool arguments containing email_id

        Returns:
            Result dictionary with email content
        """
        if not self.service:
            raise Exception('Not authenticated with Gmail')

        email_id = args.get('email_id')
        include_body = args.get('include_body', True)

        message = self.service.users().messages().get(
            userId='me',
            id=email_id,
            format='full' if include_body else 'metadata'
        ).execute()

        # Extract headers
        headers = {h['name']: h['value'] for h in message['payload']['headers']}

        result = {
            'success': True,
            'id': message['id'],
            'thread_id': message.get('threadId', ''),
            'from': headers.get('From', ''),
            'to': headers.get('To', ''),
            'subject': headers.get('Subject', ''),
            'date': headers.get('Date', ''),
            'snippet': message.get('snippet', ''),
            'labels': message.get('labelIds', [])
        }

        # Extract body if requested
        if include_body:
            body = self._extract_body(message['payload'])
            result['body'] = body

        return result

    async def _mark_as_read(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Mark an email as read.

        Args:
            args: Tool arguments containing email_id

        Returns:
            Result dictionary
        """
        if not self.service:
            raise Exception('Not authenticated with Gmail')

        email_id = args.get('email_id')

        # Remove UNREAD label
        self.service.users().messages().modify(
            userId='me',
            id=email_id,
            body={'removeLabelIds': ['UNREAD']}
        ).execute()

        logger.info(f'Marked email {email_id} as read')

        return {
            'success': True,
            'email_id': email_id,
            'status': 'read',
            'timestamp': datetime.now().isoformat()
        }

    def _create_message(self, to: str, subject: str, body: str,
                        html: bool = False, cc: str = None,
                        bcc: str = None, attachment_paths: List[str] = None) -> Dict:
        """
        Create a MIME message for Gmail API.

        Args:
            to: Recipient email
            subject: Email subject
            body: Email body
            html: Whether body is HTML
            cc: CC recipients
            bcc: BCC recipients
            attachment_paths: List of file paths to attach

        Returns:
            Base64-encoded message dictionary
        """
        message = MIMEMultipart()
        message['to'] = to
        message['subject'] = subject

        if cc:
            message['cc'] = cc

        # Add body
        mime_type = 'html' if html else 'plain'
        message.attach(MIMEText(body, mime_type))

        # Add attachments
        if attachment_paths:
            for file_path in attachment_paths:
                self._attach_file(message, file_path)

        # Encode message
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()

        return {'raw': raw_message}

    def _attach_file(self, message: MIMEMultipart, file_path: str):
        """
        Attach a file to the message.

        Args:
            message: MIME message
            file_path: Path to file
        """
        try:
            with open(file_path, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())

            encoders.encode_base64(part)

            # Add header with filename
            filename = Path(file_path).name
            part.add_header(
                'Content-Disposition',
                f'attachment; filename="{filename}"'
            )

            message.attach(part)
            logger.info(f'Attached file: {filename}')

        except Exception as e:
            logger.error(f'Failed to attach file {file_path}: {e}')
            raise

    def _extract_body(self, payload: Dict) -> str:
        """
        Extract email body from payload.

        Args:
            payload: Gmail message payload

        Returns:
            Email body text
        """
        body = ''

        # Check for multipart
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        data = base64.urlsafe_b64decode(part['body']['data']).decode()
                        body += data
                elif part['mimeType'] == 'text/html':
                    if 'data' in part['body']:
                        data = base64.urlsafe_b64decode(part['body']['data']).decode()
                        if not body:  # Use HTML if no plain text
                            body = data

        # Check for single part
        elif 'body' in payload:
            if 'data' in payload['body']:
                body = base64.urlsafe_b64decode(payload['body']['data']).decode()

        return body

    async def run(self):
        """Run the MCP server using stdio transport."""
        logger.info('Starting Email MCP Server...')

        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Email MCP Server')
    parser.add_argument(
        '--credentials-dir',
        type=str,
        default=None,
        help='Path to credentials directory'
    )

    args = parser.parse_args()

    server = EmailMCPServer(args.credentials_dir)

    try:
        import asyncio
        asyncio.run(server.run())
    except KeyboardInterrupt:
        logger.info('Email MCP Server stopped')


if __name__ == '__main__':
    main()
