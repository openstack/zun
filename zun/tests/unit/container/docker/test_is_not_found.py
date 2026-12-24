#    Licensed under the Apache License, Version 2.0 (the "License"); you may
#    not use this file except in compliance with the License. You may obtain
#    a copy of the License at
#
#         http://www.apache.org/licenses/LICENSE-2.0
#
#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
#    WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
#    License for the specific language governing permissions and limitations
#    under the License.

from docker import errors
import requests

from zun.common import exception
from zun.container.docker import driver
from zun.tests import base

# A container id that happens to have the digits in it.
ID = '9f2c1a404b7d' + '0' * 52


def _answered(status, reason, explanation):
    response = requests.Response()
    response.status_code = status
    response.reason = reason
    response.url = ('http+docker://localhost/v1.43/containers/%s/stop'
                    % ID)
    return errors.APIError('%d %s' % (status, reason), response=response,
                           explanation=explanation)


class TestIsNotFound(base.TestCase):

    def test_server_error_about_an_id_with_the_digits(self):
        failed = _answered(500, 'Internal Server Error',
                           'cannot stop container')

        self.assertIn('404', str(failed))
        self.assertFalse(driver.is_not_found(failed))

    def test_not_found(self):
        self.assertTrue(driver.is_not_found(
            _answered(404, 'Not Found', 'No such container: ' + ID)))

    def test_error_without_a_status(self):
        self.assertTrue(driver.is_not_found(exception.DockerError(
            error_msg='404 Client Error for http+docker://localhost/v1.43/'
                      'containers/c1/json: Not Found ("No such container: '
                      'c1")')))
        self.assertFalse(driver.is_not_found(exception.DockerError(
            error_msg='500 Server Error for http+docker://localhost/v1.43/'
                      'containers/%s/json: Internal Server Error' % ID)))
